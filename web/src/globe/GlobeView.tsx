/**
 * CesiumJS globe: renders every visible satellite as a point (positions come
 * from the propagation worker), plus orbit, ground track, footprint and the
 * observer for the selected satellite.
 *
 * Cesium's own Animation and Timeline widgets provide play/pause, time warp
 * (forwards and backwards) and scrubbing.
 */

import {
  ArcType,
  BoundingSphere,
  buildModuleUrl,
  CallbackPositionProperty,
  CallbackProperty,
  Cartesian2,
  Cartesian3,
  Cartographic,
  ClockRange,
  ClockStep,
  Color,
  ColorMaterialProperty,
  Credit,
  Ellipsoid,
  Entity,
  HeightReference,
  ImageryLayer,
  Ion,
  JulianDate,
  Label,
  LabelCollection,
  LabelStyle,
  Math as CMath,
  NearFarScalar,
  OpenStreetMapImageryProvider,
  PointPrimitive,
  PointPrimitiveCollection,
  PolylineDashMaterialProperty,
  ScreenSpaceEventHandler,
  ScreenSpaceEventType,
  TileMapServiceImageryProvider,
  UrlTemplateImageryProvider,
  VerticalOrigin,
  Viewer,
  createWorldImageryAsync,
  defined,
} from 'cesium';
import 'cesium/Build/Cesium/Widgets/widgets.css';
import { forwardRef, useEffect, useImperativeHandle, useRef } from 'react';
import type { SatRec } from 'satellite.js';
import { BulkPropagator } from '../lib/BulkPropagator';
import { ORBIT_COLORS } from '../lib/colors';
import {
  EARTH_RADIUS_KM,
  footprintCentralAngle,
  geoState,
  groundTrack,
  lookAngles,
  orbitClass,
  orbitRingEcef,
  satrecFromOmm,
} from '../lib/orbit';
import type { FrontendConfig, Observer, SatelliteElements } from '../types';

export interface DisplayOptions {
  labels: boolean;
  lighting: boolean;
  orbit: boolean;
  track: boolean;
  footprint: boolean;
}

export interface GlobeHandle {
  setTime(date: Date): void;
  goLive(): void;
  setMultiplier(multiplier: number): void;
  getTime(): Date;
  flyHome(): void;
}

interface Props {
  config: FrontendConfig;
  satellites: SatelliteElements[];
  selected: SatelliteElements | null;
  observer: Observer | null;
  display: DisplayOptions;
  follow: boolean;
  pickMode: boolean;
  onSelect(id: number | null): void;
  onPickLocation(lat: number, lon: number): void;
  onTime(date: Date, multiplier: number, live: boolean): void;
  /** Called when the 3D view cannot be created (usually: no WebGL). */
  onError?(message: string): void;
}

function createImagery(config: FrontendConfig): ImageryLayer {
  if (config.cesium_ion_token) Ion.defaultAccessToken = config.cesium_ion_token;
  switch (config.imagery_provider) {
    case 'osm':
      return new ImageryLayer(new OpenStreetMapImageryProvider({ url: 'https://tile.openstreetmap.org/' }));
    case 'custom':
      if (config.imagery_url)
        return new ImageryLayer(
          new UrlTemplateImageryProvider({
            url: config.imagery_url,
            credit: config.imagery_credit ? new Credit(config.imagery_credit) : undefined,
          }),
        );
      break;
    case 'ion':
      if (config.cesium_ion_token) return ImageryLayer.fromProviderAsync(createWorldImageryAsync());
      break;
  }
  // Natural Earth II imagery ships with Cesium: works fully offline.
  return ImageryLayer.fromProviderAsync(
    TileMapServiceImageryProvider.fromUrl(buildModuleUrl('Assets/Textures/NaturalEarthII')),
  );
}

const kmToCartesian = (p: [number, number, number]) => new Cartesian3(p[0] * 1000, p[1] * 1000, p[2] * 1000);

export const GlobeView = forwardRef<GlobeHandle, Props>(function GlobeView(props, ref) {
  const container = useRef<HTMLDivElement>(null);
  const viewerRef = useRef<Viewer | null>(null);
  const pointsRef = useRef<PointPrimitiveCollection | null>(null);
  const labelsRef = useRef<LabelCollection | null>(null);
  const pointIndex = useRef<Map<number, PointPrimitive>>(new Map());
  const labelIndex = useRef<Map<number, Label>>(new Map());
  const propagatorRef = useRef<BulkPropagator | null>(null);
  const satsRef = useRef<SatelliteElements[]>([]);
  const selectedRec = useRef<{ id: number; rec: SatRec; sat: SatelliteElements } | null>(null);
  const selectedEntity = useRef<Entity | null>(null);
  const overlayEntities = useRef<Entity[]>([]);
  const observerEntity = useRef<Entity | null>(null);
  const lastOverlayTime = useRef<number>(NaN);
  const propsRef = useRef(props);
  propsRef.current = props;

  // ------------------------------------------------------------------ setup
  useEffect(() => {
    if (!container.current) return;
    const now = JulianDate.now();
    let viewer: Viewer;
    try {
      viewer = createViewer(container.current);
    } catch (err) {
      propsRef.current.onError?.(err instanceof Error ? err.message : String(err));
      return;
    }
    function createViewer(el: HTMLElement) {
      return new Viewer(el, {
      baseLayer: createImagery(props.config),
      baseLayerPicker: false,
      geocoder: false,
      homeButton: true,
      sceneModePicker: true,
      navigationHelpButton: false,
      fullscreenButton: false,
      infoBox: false,
      selectionIndicator: false,
      animation: true,
      timeline: true,
      shouldAnimate: true,
      });
    }
    viewerRef.current = viewer;
    viewer.scene.globe.enableLighting = props.display.lighting;
    viewer.scene.globe.showGroundAtmosphere = true;
    viewer.scene.screenSpaceCameraController.minimumZoomDistance = 50_000;
    viewer.camera.setView({ destination: Cartesian3.fromDegrees(-30, 0, 25_000_000) });

    const clock = viewer.clock;
    clock.startTime = JulianDate.addHours(now, -24, new JulianDate());
    clock.stopTime = JulianDate.addHours(now, 72, new JulianDate());
    clock.currentTime = now.clone();
    clock.clockRange = ClockRange.UNBOUNDED;
    clock.clockStep = ClockStep.SYSTEM_CLOCK_MULTIPLIER;
    clock.multiplier = 1;
    viewer.timeline.zoomTo(clock.startTime, clock.stopTime);

    const points = viewer.scene.primitives.add(new PointPrimitiveCollection()) as PointPrimitiveCollection;
    const labels = viewer.scene.primitives.add(new LabelCollection()) as LabelCollection;
    pointsRef.current = points;
    labelsRef.current = labels;

    const propagator = new BulkPropagator((positions) => {
      const sats = satsRef.current;
      const pts = pointIndex.current;
      const lbls = labelIndex.current;
      for (let i = 0; i < sats.length; i++) {
        const point = pts.get(sats[i].norad_id);
        if (!point) continue;
        const x = positions[i * 3];
        if (Number.isNaN(x)) {
          point.show = false;
          continue;
        }
        point.show = true;
        point.position = new Cartesian3(x, positions[i * 3 + 1], positions[i * 3 + 2]);
        const label = lbls.get(sats[i].norad_id);
        if (label) label.position = point.position;
      }
    });
    propagatorRef.current = propagator;

    // Drive propagation, overlays and React time updates from the render loop.
    let lastReport = 0;
    const onPreRender = () => {
      const t = JulianDate.toDate(clock.currentTime);
      propagator.request(t.getTime());
      updateOverlays(t);
      const wall = performance.now();
      if (wall - lastReport > 250) {
        lastReport = wall;
        const live =
          clock.shouldAnimate &&
          clock.multiplier === 1 &&
          Math.abs(JulianDate.secondsDifference(clock.currentTime, JulianDate.now())) < 5;
        propsRef.current.onTime(t, clock.shouldAnimate ? clock.multiplier : 0, live);
      }
    };
    viewer.scene.preRender.addEventListener(onPreRender);

    // Picking: select a satellite, or set the observer in pick mode.
    const handler = new ScreenSpaceEventHandler(viewer.scene.canvas);
    handler.setInputAction((e: { position: Cartesian2 }) => {
      const p = propsRef.current;
      if (p.pickMode) {
        const ray = viewer.camera.getPickRay(e.position);
        const cart = ray && viewer.scene.globe.pick(ray, viewer.scene);
        if (cart) {
          const c = Cartographic.fromCartesian(cart);
          p.onPickLocation(CMath.toDegrees(c.latitude), CMath.toDegrees(c.longitude));
        }
        return;
      }
      const picked = viewer.scene.pick(e.position);
      if (defined(picked) && typeof picked.id === 'number') p.onSelect(picked.id);
      else if (defined(picked) && picked.id === selectedEntity.current) return;
      else p.onSelect(null);
    }, ScreenSpaceEventType.LEFT_CLICK);

    return () => {
      handler.destroy();
      propagator.dispose();
      viewer.destroy();
      viewerRef.current = null;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // --------------------------------------------------------- satellite set
  useEffect(() => {
    const points = pointsRef.current;
    const labels = labelsRef.current;
    if (!points || !labels) return;
    points.removeAll();
    labels.removeAll();
    pointIndex.current.clear();
    labelIndex.current.clear();
    const showLabels = props.display.labels && props.satellites.length <= 400;
    for (const sat of props.satellites) {
      const color = Color.fromCssColorString(ORBIT_COLORS[orbitClass(sat.omm)]);
      const point = points.add({
        id: sat.norad_id,
        position: Cartesian3.ZERO,
        pixelSize: 5,
        color,
        outlineColor: Color.BLACK.withAlpha(0.6),
        outlineWidth: 1,
        scaleByDistance: new NearFarScalar(1.5e6, 1.6, 8.0e7, 0.7),
        show: false,
      });
      if (showLabels) {
        const label = labels.add({
          text: sat.name,
          position: Cartesian3.ZERO,
          font: '12px system-ui, sans-serif',
          fillColor: Color.WHITE.withAlpha(0.85),
          outlineColor: Color.BLACK,
          outlineWidth: 2,
          style: LabelStyle.FILL_AND_OUTLINE,
          pixelOffset: new Cartesian2(8, -8),
          translucencyByDistance: new NearFarScalar(5e6, 1.0, 6e7, 0.0),
        });
        labelIndex.current.set(sat.norad_id, label);
      }
      pointIndex.current.set(sat.norad_id, point);
    }
    satsRef.current = props.satellites;
    propagatorRef.current?.setElements(props.satellites.map((s) => s.omm));
    const clock = viewerRef.current?.clock;
    if (clock) propagatorRef.current?.request(JulianDate.toDate(clock.currentTime).getTime(), true);
    highlightSelected();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [props.satellites, props.display.labels]);

  // ----------------------------------------------------------- selection
  function highlightSelected() {
    const id = propsRef.current.selected?.norad_id;
    for (const [nid, point] of pointIndex.current) {
      const isSel = nid === id;
      point.pixelSize = isSel ? 0 : 5; // the selected one is drawn as an entity
    }
  }

  useEffect(() => {
    const viewer = viewerRef.current;
    if (!viewer) return;
    if (selectedEntity.current) viewer.entities.remove(selectedEntity.current);
    selectedEntity.current = null;
    selectedRec.current = null;
    lastOverlayTime.current = NaN;

    const sat = props.selected;
    if (sat) {
      const rec = satrecFromOmm(sat.omm);
      if (rec) {
        selectedRec.current = { id: sat.norad_id, rec, sat };
        const color = Color.fromCssColorString(ORBIT_COLORS[orbitClass(sat.omm)]);
        const position = new CallbackPositionProperty((time, result) => {
          const s = geoState(rec, JulianDate.toDate(time!));
          if (!s) return undefined;
          return Cartesian3.fromElements(s.ecefKm[0] * 1000, s.ecefKm[1] * 1000, s.ecefKm[2] * 1000, result);
        }, false);
        selectedEntity.current = viewer.entities.add({
          name: sat.name,
          position,
          point: { pixelSize: 12, color: Color.WHITE, outlineColor: color, outlineWidth: 3 },
          label: {
            text: sat.name,
            font: '600 14px system-ui, sans-serif',
            fillColor: Color.WHITE,
            outlineColor: Color.BLACK,
            outlineWidth: 3,
            style: LabelStyle.FILL_AND_OUTLINE,
            verticalOrigin: VerticalOrigin.BOTTOM,
            pixelOffset: new Cartesian2(0, -14),
          },
        });
      }
    }
    rebuildOverlays();
    highlightSelected();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [props.selected?.norad_id, props.selected?.epoch]);

  useEffect(() => {
    const viewer = viewerRef.current;
    if (!viewer) return;
    if (props.follow && selectedEntity.current) {
      viewer.trackedEntity = selectedEntity.current;
    } else if (viewer.trackedEntity) {
      viewer.trackedEntity = undefined;
    }
  }, [props.follow, props.selected?.norad_id]);

  // Orbit ring, ground track, footprint and observer line.
  //
  // The entities are created once per selection (or when display options /
  // observer change). Their positions come from CallbackProperty objects that
  // read the arrays below, which updateOverlays() refreshes as time moves.
  // Replacing the entities instead would make the lines blink: Cesium builds
  // static polylines asynchronously, leaving empty frames in between.
  const overlayCache = useRef<{ ring: Cartesian3[]; past: Cartesian3[]; future: Cartesian3[] }>({
    ring: [],
    past: [],
    future: [],
  });

  function rebuildOverlays() {
    const viewer = viewerRef.current;
    if (!viewer) return;
    for (const e of overlayEntities.current) viewer.entities.remove(e);
    overlayEntities.current = [];
    lastOverlayTime.current = NaN;
    const sel = selectedRec.current;
    if (!sel) return;

    const { display, observer } = propsRef.current;
    const color = Color.fromCssColorString(ORBIT_COLORS[orbitClass(sel.sat.omm)]);
    const cache = overlayCache.current;
    const clock = viewer.clock;
    const rec = sel.rec;
    const add = (e: Entity.ConstructorOptions) => overlayEntities.current.push(viewer.entities.add(e));
    const dynamic = (get: () => Cartesian3[]) => new CallbackProperty(get, false);

    // Fill the caches now so the first frame already has the lines.
    updateOverlays(JulianDate.toDate(clock.currentTime), true);

    if (display.orbit) {
      add({
        polyline: {
          positions: dynamic(() => cache.ring),
          width: 1.5,
          material: color.withAlpha(0.8),
          arcType: ArcType.NONE,
        },
      });
    }
    if (display.track) {
      add({
        polyline: {
          positions: dynamic(() => cache.past),
          width: 2,
          material: new PolylineDashMaterialProperty({ color: color.withAlpha(0.5), dashLength: 12 }),
          arcType: ArcType.GEODESIC,
        },
      });
      add({
        polyline: {
          positions: dynamic(() => cache.future),
          width: 2.5,
          material: color.withAlpha(0.95),
          arcType: ArcType.GEODESIC,
        },
      });
    }
    if (display.footprint) {
      add({
        position: new CallbackPositionProperty((time, result) => {
          const s = geoState(rec, JulianDate.toDate(time ?? clock.currentTime));
          return s ? Cartesian3.fromDegrees(s.longitude, s.latitude, 0, Ellipsoid.WGS84, result) : undefined;
        }, false),
        ellipse: {
          semiMajorAxis: new CallbackProperty(() => footprintRadius(rec, clock.currentTime), false),
          semiMinorAxis: new CallbackProperty(() => footprintRadius(rec, clock.currentTime), false),
          material: new ColorMaterialProperty(color.withAlpha(0.12)),
          outline: true,
          outlineColor: color.withAlpha(0.6),
          heightReference: HeightReference.NONE,
          height: 0,
        },
      });
    }
    if (observer) {
      const obsPos = Cartesian3.fromDegrees(observer.longitude, observer.latitude, observer.altitudeM);
      add({
        polyline: {
          positions: new CallbackProperty(() => {
            const d = JulianDate.toDate(clock.currentTime);
            const look = lookAngles(rec, d, observer);
            const s = geoState(rec, d);
            if (!look || !s || look.elevationDeg < 0) return [];
            return [obsPos, kmToCartesian(s.ecefKm)];
          }, false),
          width: 1.5,
          material: new PolylineDashMaterialProperty({ color: Color.WHITE.withAlpha(0.8), dashLength: 8 }),
          arcType: ArcType.NONE,
        },
      });
    }
  }

  /** Recompute orbit/track points when simulated time moved by more than 20 s. */
  function updateOverlays(date: Date, force = false) {
    const sel = selectedRec.current;
    if (!sel) return;
    const t = date.getTime();
    if (!force && !Number.isNaN(lastOverlayTime.current) && Math.abs(t - lastOverlayTime.current) < 20_000) return;
    lastOverlayTime.current = t;
    const { display } = propsRef.current;
    const cache = overlayCache.current;
    cache.ring = display.orbit ? orbitRingEcef(sel.rec, sel.sat.omm, date).map(kmToCartesian) : [];
    if (display.track) {
      const period = 1440 / sel.sat.omm.MEAN_MOTION;
      const span = Math.min(period, 240);
      const step = Math.max(10, Math.round((span * 60) / 300));
      const toPositions = (pts: { lon: number; lat: number }[]) =>
        pts.length > 1 ? Cartesian3.fromDegreesArray(pts.flatMap((p) => [p.lon, p.lat])) : [];
      cache.past = toPositions(groundTrack(sel.rec, date, -span, 0, step));
      cache.future = toPositions(groundTrack(sel.rec, date, 0, span, step));
    } else {
      cache.past = [];
      cache.future = [];
    }
  }

  // ------------------------------------------------------------- observer
  useEffect(() => {
    const viewer = viewerRef.current;
    if (!viewer) return;
    if (observerEntity.current) viewer.entities.remove(observerEntity.current);
    observerEntity.current = null;
    rebuildOverlays(); // line of sight depends on the observer
    const o = props.observer;
    if (!o) return;
    observerEntity.current = viewer.entities.add({
      position: Cartesian3.fromDegrees(o.longitude, o.latitude, o.altitudeM),
      point: { pixelSize: 9, color: Color.fromCssColorString('#63b3ed'), outlineColor: Color.WHITE, outlineWidth: 2 },
      label: {
        text: o.label || '⌖',
        font: '12px system-ui, sans-serif',
        pixelOffset: new Cartesian2(0, 18),
        style: LabelStyle.FILL_AND_OUTLINE,
        outlineWidth: 2,
        outlineColor: Color.BLACK,
      },
    });
  }, [props.observer]);

  // ------------------------------------------------------- display toggles
  useEffect(() => {
    const viewer = viewerRef.current;
    if (!viewer) return;
    viewer.scene.globe.enableLighting = props.display.lighting;
    rebuildOverlays();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [props.display]);

  useEffect(() => {
    if (container.current) container.current.style.cursor = props.pickMode ? 'crosshair' : '';
  }, [props.pickMode]);

  // ------------------------------------------------------------- handle API
  useImperativeHandle(ref, () => ({
    setTime(date: Date) {
      const viewer = viewerRef.current;
      if (!viewer) return;
      viewer.clock.currentTime = JulianDate.fromDate(date);
      lastOverlayTime.current = NaN;
    },
    goLive() {
      const viewer = viewerRef.current;
      if (!viewer) return;
      viewer.clock.currentTime = JulianDate.now();
      viewer.clock.multiplier = 1;
      viewer.clock.shouldAnimate = true;
      lastOverlayTime.current = NaN;
    },
    setMultiplier(multiplier: number) {
      const viewer = viewerRef.current;
      if (!viewer) return;
      viewer.clock.multiplier = multiplier;
      viewer.clock.shouldAnimate = multiplier !== 0;
    },
    getTime() {
      const viewer = viewerRef.current;
      return viewer ? JulianDate.toDate(viewer.clock.currentTime) : new Date();
    },
    flyHome() {
      viewerRef.current?.camera.flyToBoundingSphere(new BoundingSphere(Cartesian3.ZERO, EARTH_RADIUS_KM * 1000 * 3));
    },
  }));

  return <div ref={container} className="globe" />;
});

function footprintRadius(rec: SatRec, time: JulianDate): number {
  const s = geoState(rec, JulianDate.toDate(time));
  if (!s) return 1;
  return footprintCentralAngle(s.altitudeKm) * EARTH_RADIUS_KM * 1000;
}
