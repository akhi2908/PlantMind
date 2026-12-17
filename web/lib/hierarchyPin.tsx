"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import { buildHierarchy, findNode, workScope, type HierNode, type WorkScope } from "./hierarchy";
import { useSession } from "./session";
import type { PlantView } from "./types";

/** localStorage key kept from PR #40 so existing scoped selections survive. */
const STORAGE_KEY = "plantmind.hierarchyPin";

export type HierarchyPin = { id: string; label: string };

type HierarchyPinState = {
  /** Active global scope (null = unscoped / full lists). */
  pin: HierarchyPin | null;
  roots: HierNode[];
  scope: WorkScope | null;
  pinnedNode: HierNode | null;
  /** Selecting a node sets global scope immediately (select = filter). */
  setPin: (node: { id: string; label: string }) => void;
  /** Resolve id against roots and set scope; no-op if unknown. */
  selectId: (id: string) => void;
  /** Clear global scope (show full lists). */
  unpin: () => void;
  isPinned: (id: string | null | undefined) => boolean;
};

const HierarchyPinContext = createContext<HierarchyPinState | null>(null);

/** Parse localStorage payload; used by the provider and unit tests. */
export function parseStoredPin(raw: string | null): HierarchyPin | null {
  if (!raw) return null;
  try {
    const parsed = JSON.parse(raw) as Partial<HierarchyPin>;
    if (typeof parsed.id === "string" && parsed.id && typeof parsed.label === "string") {
      return { id: parsed.id, label: parsed.label };
    }
  } catch {
    /* ignore corrupt pin payload */
  }
  return null;
}

/** Resolve subtree scope for a stored pin against loaded hierarchy roots. */
export function scopeForPin(roots: HierNode[], pin: HierarchyPin | null): WorkScope | null {
  if (!pin || roots.length === 0) return null;
  const node = findNode(roots, pin.id);
  return node ? workScope(node) : null;
}

function readStored(): HierarchyPin | null {
  if (typeof window === "undefined") return null;
  return parseStoredPin(localStorage.getItem(STORAGE_KEY));
}

function writeStored(pin: HierarchyPin | null) {
  if (typeof window === "undefined") return;
  if (!pin) localStorage.removeItem(STORAGE_KEY);
  else localStorage.setItem(STORAGE_KEY, JSON.stringify(pin));
}

export function HierarchyPinProvider({ children }: { children: ReactNode }) {
  const { api, sid } = useSession();
  const [pin, setPinState] = useState<HierarchyPin | null>(null);
  const [hydrated, setHydrated] = useState(false);
  const [roots, setRoots] = useState<HierNode[]>([]);

  useEffect(() => {
    setPinState(readStored());
    setHydrated(true);
  }, []);

  useEffect(() => {
    if (!sid) {
      setRoots([]);
      return;
    }
    let cancelled = false;
    api<PlantView>("/plant")
      .then((view) => {
        if (!cancelled) setRoots(buildHierarchy(view));
      })
      .catch(() => {
        if (!cancelled) setRoots([]);
      });
    return () => {
      cancelled = true;
    };
  }, [sid, api]);

  useEffect(() => {
    if (!hydrated || !pin || roots.length === 0) return;
    const node = findNode(roots, pin.id);
    if (node && node.label !== pin.label) {
      const next = { id: pin.id, label: node.label };
      setPinState(next);
      writeStored(next);
    }
  }, [hydrated, pin, roots]);

  const setPin = useCallback((node: { id: string; label: string }) => {
    const next = { id: node.id, label: node.label };
    setPinState(next);
    writeStored(next);
  }, []);

  const selectId = useCallback(
    (id: string) => {
      const node = findNode(roots, id);
      if (!node) return;
      setPin({ id: node.id, label: node.label });
    },
    [roots, setPin],
  );

  const unpin = useCallback(() => {
    setPinState(null);
    writeStored(null);
  }, []);

  const pinnedNode = useMemo(() => (pin ? findNode(roots, pin.id) : null), [pin, roots]);
  const scope = useMemo(() => scopeForPin(roots, hydrated ? pin : null), [hydrated, pin, roots]);

  const isPinned = useCallback((id: string | null | undefined) => !!id && pin?.id === id, [pin]);

  const value = useMemo(
    () => ({
      pin: hydrated ? pin : null,
      roots,
      scope,
      pinnedNode,
      setPin,
      selectId,
      unpin,
      isPinned,
    }),
    [hydrated, pin, roots, scope, pinnedNode, setPin, selectId, unpin, isPinned],
  );

  return <HierarchyPinContext.Provider value={value}>{children}</HierarchyPinContext.Provider>;
}

export function useHierarchyPin(): HierarchyPinState {
  const ctx = useContext(HierarchyPinContext);
  if (!ctx) throw new Error("HierarchyPinProvider missing");
  return ctx;
}
