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

const STORAGE_KEY = "plantmind.hierarchyPin";

export type HierarchyPin = { id: string; label: string };

type HierarchyPinState = {
  pin: HierarchyPin | null;
  roots: HierNode[];
  scope: WorkScope | null;
  pinnedNode: HierNode | null;
  setPin: (node: { id: string; label: string }) => void;
  unpin: () => void;
  isPinned: (id: string | null | undefined) => boolean;
};

const HierarchyPinContext = createContext<HierarchyPinState | null>(null);

function readStored(): HierarchyPin | null {
  if (typeof window === "undefined") return null;
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw) as Partial<HierarchyPin>;
    if (typeof parsed.id === "string" && parsed.id && typeof parsed.label === "string") {
      return { id: parsed.id, label: parsed.label };
    }
  } catch {
    /* ignore corrupt pin payload */
  }
  return null;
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

  const unpin = useCallback(() => {
    setPinState(null);
    writeStored(null);
  }, []);

  const pinnedNode = useMemo(() => (pin ? findNode(roots, pin.id) : null), [pin, roots]);
  const scope = useMemo(() => (pinnedNode ? workScope(pinnedNode) : null), [pinnedNode]);

  const isPinned = useCallback((id: string | null | undefined) => !!id && pin?.id === id, [pin]);

  const value = useMemo(
    () => ({ pin: hydrated ? pin : null, roots, scope, pinnedNode, setPin, unpin, isPinned }),
    [hydrated, pin, roots, scope, pinnedNode, setPin, unpin, isPinned],
  );

  return <HierarchyPinContext.Provider value={value}>{children}</HierarchyPinContext.Provider>;
}

export function useHierarchyPin(): HierarchyPinState {
  const ctx = useContext(HierarchyPinContext);
  if (!ctx) throw new Error("HierarchyPinProvider missing");
  return ctx;
}
