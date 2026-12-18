export type ModelParameter = {
  name: string;
  label: string;
  help: string;
  group: string;
  kind: "int" | "float" | "duration";
  key: boolean;
  value: number | string;
  pack_value: number | string;
  edited: boolean;
};

export type AnalyticsModel = {
  id: string;
  name: string;
  method: string;
  detects: string;
  writes: string;
  edge: string;
  edited: boolean;
  parameters: ModelParameter[];
};

export function showValue(v: number | string): string {
  return String(v);
}
