export type InputMode = 'upload' | 'paste' | 'paired';
export type AssemblyMode = 'separate' | 'combined';
export type TemplateType = 'insert' | 'backbone';

export type PrimerSettings = {
  insert_min_anneal_length: number;
  backbone_min_anneal_length: number;
  max_anneal_length: number;
  target_tm_min: number;
  target_tm_max: number;
  max_tm_delta: number;
  min_gc_percent: number;
  max_gc_percent: number;
  homology_length: number;
};

export type BackboneInput = {
  name: string;
  sequence: string;
  left_boundary?: number | null;
  right_boundary?: number | null;
};

export type InsertRow = {
  construct_name: string;
  group_id: string;
  insert_name: string;
  order: number;
  sequence: string;
  orientation: '+' | '-';
};

export type ImportPreviewRow = {
  row_number: number;
  construct_name: string;
  group_id: string;
  insert_name: string;
  order: number;
  orientation: string;
  sequence_length: number;
};

export type ImportPreviewResponse = {
  preview_rows: ImportPreviewRow[];
  groups: string[];
  warnings: string[];
  rows: InsertRow[];
};

export type PastePreviewRequest = {
  text: string;
  assembly_mode: AssemblyMode;
  construct_name: string;
  default_orientation: '+' | '-';
};

export type PrimerResult = {
  construct_name: string;
  group_id: string;
  insert_name: string;
  primer_name: string;
  primer_role: 'F' | 'R';
  template_type: TemplateType;
  primer_target: string;
  full_primer_sequence: string;
  anneal_sequence: string;
  homology_arm_sequence: string;
  primer_length: number;
  anneal_length: number;
  homology_length: number;
  gc_percent: number;
  tm: number;
  warnings: string[];
};

export type PrimerDesignRequest = {
  backbone: BackboneInput;
  inserts: InsertRow[];
  settings: PrimerSettings;
};

export type PrimerDesignResponse = {
  results: PrimerResult[];
  summary: {
    construct_count: number;
    insert_count: number;
    primer_count: number;
  };
  warnings: string[];
};
