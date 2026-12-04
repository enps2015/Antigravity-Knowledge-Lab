export type DataState =
  | "VALID"
  | "ZERO_REAL"
  | "MISSING_STRUCTURAL"
  | "MISSING_DECLARATION_NEG"
  | "MISSING_NO_STATION"
  | "MISSING_COLLECTION_FAIL"
  | "PARTIAL_PERIOD"
  | "EXTERNAL_UNAVAILABLE"
  | "SUPPRESSED_SDC";

export type EpistemicLevel = "Validado" | "Exercitado" | "Documentado" | "Disponível";

export interface TypedMetric<T = number | string> {
  value: T | null;
  state: DataState;
}

export interface TransparencyCard {
  fonte: string;
  periodo: string;
  territorio: string;
  unidade: string;
  denominador: string | null;
  formula: string;
  cobertura: string;
  dados_ausentes: string;
  transformacoes: string;
  versao: string;
  limitacoes: string[];
  epistemic_level: EpistemicLevel;
  evidence_nature: string;
  m7_audit_anchor: string;
  m8_protocol_anchor: string;
}

export interface ReleaseEnvelope<T> {
  contract_version: string;
  release_id: string;
  module: "M1" | "M2" | "M3" | "M4" | "M5" | "M6" | "M7" | "M8";
  resource: string;
  epistemic_level: EpistemicLevel;
  state_flags: {
    has_partial_period: boolean;
    partial_years: number[];
    sdc_threshold_k: number;
    sdc_applied: boolean;
  };
  transparency_card: TransparencyCard;
  data: T;
}

export interface LatestReleasePointer {
  release_id: string;
  reference_date: string;
  base_path: string;
  manifest_sha256: string;
  sdc_gate_status: "APPROVED" | "BLOCKED";
  total_bundle_bytes: number;
}

export interface OverviewMunicipality {
  cod_ibge_7: string;
  municipio: string;
  pop_censo_2022: TypedMetric<number>;
  pop_2023: TypedMetric<number>;
  pop_2025: TypedMetric<number>;
  aih_res_2025: TypedMetric<number>;
  aih_loc_2025: TypedMetric<number>;
  aih_res_2026_parcial_9m: TypedMetric<number>;
  censo2022_agua_rede_pct: TypedMetric<number>;
  censo2022_esgoto_ligado_pct: TypedMetric<number>;
  sinisa2024_ies0001_pct: TypedMetric<number>;
  has_inmet_local: boolean;
  estacao_inmet: string | null;
  inmet_status: TypedMetric<string>;
  cobertura_media_7vars_pct: number;
  series: Array<{
    ano: number;
    ano_incompleto: boolean;
    pop_ibge: TypedMetric<number>;
    aih_res_a00_a09: TypedMetric<number>;
  }>;
  observacao_2026: string;
}

export interface OverviewData {
  territory_scope: {
    name: string;
    municipalities_count: number;
    pre_2023_count: number;
    barcarena_vigencia_inicio: number;
  };
  editorial_contrast: {
    shows: string[];
    does_not_prove: string[];
  };
  rmb_summary: {
    pop_censo_2022: number;
    pop_est_2025: number;
    aih_res_2025_12m: number;
    aih_res_2026_9m_parcial: number;
    pct_lt5_2025: number;
    pct_lt5_2026_parcial: number;
    inmet_pop_covered_pct: number;
    inmet_pop_uncovered_pct: number;
  };
  kpis: Array<{
    id: string;
    label: string;
    value: TypedMetric<number>;
    unit: string;
    period: string;
    note: string;
  }>;
  annual_series: Array<{
    ano: number;
    ano_incompleto: boolean;
    pop_ibge: TypedMetric<number>;
    sih_tabnet_res_a00_a09: TypedMetric<number>;
    sih_rd_res_a00_a09: TypedMetric<number>;
    sanitation_regime: string;
  }>;
  domain_coverage: Array<Record<string, string>>;
  ana_status: {
    state: DataState;
    epistemic_level: EpistemicLevel;
    http_statuses: number[];
    usable_data_obtained: boolean;
    message: string;
  };
  municipalities: OverviewMunicipality[];
}

export interface TerritorialMunicipality {
  cod_ibge_7: string;
  cod_ibge_6: string;
  municipio: string;
  vigencia_legal_inicio: number;
  in_historico_7_pre2023: boolean;
  pop_2025: TypedMetric<number>;
  censo2022_agua_rede_pct: TypedMetric<number>;
  censo2022_esgoto_ligado_pct: TypedMetric<number>;
  censo2022_fossa_rudimentar_pct: TypedMetric<number>;
  sinisa2024_iag0001_pct: TypedMetric<number>;
  sinisa_ies0001: TypedMetric<number>;
  sinisa_gm_esgoto_status: string;
  sih_res_2025: TypedMetric<number>;
  sih_loc_2025: TypedMetric<number>;
  razao_loc_sobre_res_2025: number;
  taxa_sus_dep_100k_2025: number;
  taxa_lt5_100k_2025: number;
  sih_rd_2026_9m_parcial: TypedMetric<number>;
  has_inmet_local: boolean;
  scores: {
    A: number;
    A_sens_20_40_40: number;
    B: number;
    C: number;
    D: number;
  };
  positions: {
    A: number;
    A_zscore: number;
    A_rank: number;
    A_sens: number;
    B: number;
    C: number;
    D: number;
    sinisa_2024_n5: TypedMetric<number>;
  };
  sensitivity: {
    amplitude_intra_A: number;
    amplitude_intra_B: number;
    amplitude_A_D: number;
    stability_label: string;
  };
}

export interface TerritorialData {
  no_universal_ranking_warning: string;
  geometry_provenance_note: string;
  scenarios: Array<{
    id: "A" | "B" | "C" | "D";
    title: string;
    description: string;
    source: string;
    limitation: string;
  }>;
  sinisa_excluded_cods: string[];
  municipalities: TerritorialMunicipality[];
}

export interface QualityData {
  public_datasets: Array<{
    path: string;
    category: string;
    agency: string;
    period: string;
    bytes: number;
    sha256: string;
    git_tracked: boolean;
  }>;
  domain_coverage_summary: Array<Record<string, string>>;
  coverage_matrix_8x10: Array<{
    cod_ibge_7: string;
    municipio: string;
    ano: number;
    ano_incompleto: boolean;
    pop_state: DataState;
    sanitation_state: DataState;
    sih_state: DataState;
    inmet_state: DataState;
    ana_state: DataState;
    sih_loc_count: TypedMetric<number>;
  }>;
  missing_taxonomy_summary: {
    total_events: number;
    by_category: Record<string, number>;
    sample_events: Array<Record<string, string>>;
  };
  real_zeros_summary: {
    matrix_explicit_zeros_total: number;
    matrix_missing_cells_total: number;
    matrix_zero_variables: Record<string, number>;
    sih_rd_dias_perm_zero_2025: number;
    sih_rd_dias_perm_zero_2026_parcial: number;
    strict_null_vs_zero_consistency: boolean;
  };
  granularity_warning: string;
  sdc_gate_summary: {
    k_min_threshold: number;
    status: "APPROVED" | "BLOCKED";
    cross_artifact_leaks: number;
    reconstructible_small_cells_count: number;
    public_safe_outputs_count: number;
    guarantee_disclaimer: string;
    barriers: Record<string, boolean>;
  };
  local_only_summary: {
    option_c_excluded_count: number;
    option_c_excluded_bytes: number;
    public_download_allowed: boolean;
    categories: Record<string, number>;
    policy_note: string;
  };
}

export interface HealthAnnualPoint {
  ano: number;
  ano_incompleto: boolean;
  pop_ibge?: TypedMetric<number>;
  sih_tabnet_res_atend: TypedMetric<number>;
  sih_tabnet_loc_atend: TypedMetric<number>;
  sih_rd_res_cmpt: TypedMetric<number>;
  sih_rd_mov_cmpt: TypedMetric<number>;
  taxa_bruta_100k?: TypedMetric<number>;
}

export interface HealthProfileEntry {
  periodo_competencia: string;
  ano_incompleto: boolean;
  categoria: string;
  n_aihs: TypedMetric<number>;
  pct_no_periodo: TypedMetric<number>;
  status_divulgacao: string;
  regra_sdc: string;
}

export interface HealthCid10Row {
  periodo_competencia: string;
  ano_incompleto: boolean;
  categoria_cid10: string;
  descricao_cid10: string;
  n_aihs: TypedMetric<number>;
  pct_aihs: TypedMetric<number>;
  pct_lt5_anos: TypedMetric<number>;
  pct_urgencia: TypedMetric<number>;
  dias_perm_mediana: number;
  dias_perm_media: number;
  obitos_n: TypedMetric<number>;
  val_tot_soma_brl: number;
  val_tot_mediana_brl: number;
  nota_epistemica_transmissao: string;
  regra_sdc: string;
}

export interface HealthData {
  editorial_contrast: { shows: string[]; does_not_prove: string[] };
  guardrails: string[];
  reconciliation_bridge: {
    interim_total: number;
    res_rmb_total: number;
    res_rmb_2025: number;
    res_rmb_2026_parcial: number;
    res_rmb_mov_rmb: number;
    res_rmb_mov_fora_rmb: number;
    excluded_nonresidents_mov_rmb: number;
    excluded_by_year: Record<string, number>;
    excluded_by_mov_hospital_rmb: Record<string, number>;
    bridge_steps: Array<Record<string, string>>;
  };
  rmb_annual_series: HealthAnnualPoint[];
  municipal_annual_series: Array<{
    cod_ibge_7: string;
    municipio: string;
    series: HealthAnnualPoint[];
  }>;
  territorial_sih_rd_periods: Record<
    string,
    {
      MUNIC_RES: HealthProfileEntry[];
      MUNIC_MOV: HealthProfileEntry[];
    }
  >;
  monthly_cmpt_series: Array<{
    competencia_mes: string;
    periodo_competencia: string;
    ano_incompleto: boolean;
    n_aihs: TypedMetric<number>;
    pct_no_periodo: TypedMetric<number>;
  }>;
  cid10_subgroups: HealthCid10Row[];
  epidemiological_profile: {
    faixa_etaria: HealthProfileEntry[];
    sexo: HealthProfileEntry[];
    carater_atendimento: HealthProfileEntry[];
    obito_hospitalar_morte: HealthProfileEntry[];
  };
  dias_perm_zeros_reais: { "2025": number; "2026_parcial": number };
  processing_lag_summary: {
    belem_lag_2024_in_2025_count: number;
    belem_lag_by_dt_month: Record<string, number>;
    belem_lag_by_cmpt_month: Record<string, number>;
    belem_lag_by_diag: Record<string, number>;
    belem_lag_months_distribution: Record<string, number>;
    public_rows: Array<Record<string, string>>;
  };
}

export interface SanitationData {
  editorial_contrast: { shows: string[]; does_not_prove: string[] };
  guardrails: string[];
  investments_availability: {
    state: DataState;
    available: boolean;
    note: string;
  };
  municipal_snapshot: Array<{
    cod_ibge_7: string;
    municipio: string;
    prestador_agua: string;
    prestador_esgoto: string;
    gm_2024_abas_respondidas: number;
    status_completude_sinisa_2024: string;
    censo2022_agua_rede_pct: TypedMetric<number>;
    censo2022_esgoto_ligado_pct: TypedMetric<number>;
    censo2022_fossa_rudimentar_pct: TypedMetric<number>;
    sinisa_iag0001_pct: TypedMetric<number>;
    sinisa_iag0002_pct: TypedMetric<number>;
    sinisa_iag2013_perdas_pct: TypedMetric<number>;
    sinisa_ies0001_pct: TypedMetric<number>;
    sinisa_ies2003_pct: TypedMetric<number>;
    sinisa_ies2004_pct: TypedMetric<number>;
  }>;
  municipal_series: Array<{
    cod_ibge_7: string;
    municipio: string;
    snis_series: Array<{
      ano: number;
      regime: "SNIS";
      prestador: string | null;
      in055_agua_total_pct: TypedMetric<number>;
      in023_agua_urbana_pct: TypedMetric<number>;
      in049_perdas_pct: TypedMetric<number>;
      in056_esgoto_total_pct: TypedMetric<number>;
      in046_esg_trat_agua_pct: TypedMetric<number>;
      in016_esg_trat_col_pct: TypedMetric<number>;
    }>;
    sinisa_series: Array<{
      ano: number;
      regime: "SINISA";
      prestador: string | null;
      iag0001_agua_total_pct: TypedMetric<number>;
      iag0002_agua_urbana_pct: TypedMetric<number>;
      iag2013_perdas_pct: TypedMetric<number>;
      ies0001_esgoto_total_pct: TypedMetric<number>;
      ies2003_esg_trat_agua_pct: TypedMetric<number>;
      ies2004_esg_trat_col_pct: TypedMetric<number>;
    }>;
    post_2024_status: Array<{
      ano: number;
      regime: "NAO_PUBLICADO";
      status: TypedMetric<number>;
      note: string;
    }>;
  }>;
  depara_comparability_matrix: Array<Record<string, string>>;
  gm_2024_negative_declarations: Array<{
    cod_ibge_7: string;
    municipio: string;
    censo2022_esgoto_ligado_pct: number;
    censo2022_fossa_rudimentar_pct: number;
    gm_2024_services: Array<{
      servico: string;
      existe_prestacao: string;
      prestador: string | null;
    }>;
  }>;
}

export interface ClimateStationPoint {
  ano: number;
  ano_incompleto: boolean;
  periodo_obs: string;
  precip_anual_mm: TypedMetric<number>;
  precip_max_horaria_mm: TypedMetric<number>;
  precip_completude_pct: number;
  umid_completude_pct: number;
  valido_80pct: boolean;
  temp_media_c_limpa: TypedMetric<number>;
  temp_min_c: number | null;
  temp_max_c: number | null;
  temp_anomalias_lt15c: number;
  quality_note: string;
}

export interface ClimateData {
  editorial_contrast: { shows: string[]; does_not_prove: string[] };
  guardrails: string[];
  coverage_summary: {
    stations_local_count: number;
    municipalities_covered: string[];
    municipalities_uncovered: string[];
    pop_covered_pct: number;
    pop_uncovered_pct: number;
    completeness_threshold_pct: number;
  };
  local_stations: Array<{
    codigo_estacao: string;
    nome: string;
    cod_ibge_7: string;
    municipio: string;
    latitude: number;
    longitude: number;
    distancia_sede_km: number;
    excluded_months_lt80_note: string;
    series: ClimateStationPoint[];
  }>;
  municipal_coverage_status: Array<{
    cod_ibge_7: string;
    municipio: string;
    has_local_station: boolean;
    station_code: string | null;
    coverage_state: TypedMetric<string>;
    distance_to_a201_km: number;
    distance_to_a202_km: number;
    nearest_local_station: string;
    nearest_station_distance_km: number;
    extrapolation_policy: string;
  }>;
  external_reference_stations: Array<{
    codigo_estacao: string;
    estacao: string;
    uf: string;
    municipio_rmb_mais_proximo: string;
    distancia_rmb_min_km: number;
    distancia_belem_km: number;
    applicable_to_rmb: boolean;
    completude_2025_pct: number | null;
    precip_2025_mm: TypedMetric<number>;
    completude_2026_pct: number | null;
    precip_2026_parcial_mm: TypedMetric<number>;
  }>;
  ana_hydrology_status: {
    state: DataState;
    epistemic_level: EpistemicLevel;
    checked_at: string;
    usable_data_obtained: boolean;
    conclusion: string;
    probes: Array<{
      endpoint_id: string;
      http_status: number;
      usable_data: boolean;
      body_bytes: number;
    }>;
  };
}

export interface LaboratoryLagRow {
  serie_clima: string;
  janela_label: string;
  lag_meses: number;
  n_observacoes: number;
  spearman_orig_rho: number;
  spearman_orig_p_ingenuo: number;
  spearman_orig_p_holm_4lags: number | null;
  mbb_orig_ci95: string;
  mbb_orig_block_p: number;
  spearman_ajustado_rho: number;
  mbb_ajustado_ci95: string;
  mbb_ajustado_block_p: number;
  mbb_ajustado_p_holm_4lags: number | null;
  hac_pct_por_100mm: number;
  hac_ci95_pct: string;
  hac_p_valor: number;
  hac_p_holm_4lags: number | null;
  glsar2_pct_por_100mm: number;
  glsar2_ci95_pct: string;
  glsar2_p_valor: number;
  glsar2_ljungbox_lag6_p: number;
  pos2022_n: number;
  pos2022_adj_rho: number;
  pos2022_adj_p_ingenuo: number;
  source_artifact: string;
}

export interface LaboratoryNb2ExplanatoryRow {
  serie_clima: string;
  especificacao: string;
  lag_meses: number;
  n_obs: number;
  poisson_dispersao_pearson: number;
  poisson_hac_irr_100mm: number;
  poisson_hac_p: number;
  nb2_alpha: number;
  nb2_aic: number;
  nb2_hac_irr_100mm: number;
  nb2_hac_ci95: string;
  nb2_hac_p: number;
  nb2_hac_p_holm_4lags: number;
  nb2_resid_lb6_p: number;
  source_artifact: string;
}

export interface LaboratoryNb2StabilityRow {
  cenario_estabilidade: string;
  descricao: string;
  modelo: string;
  sazonalidade: string;
  lag_meses: number;
  n_obs: number;
  poisson_dispersao: number;
  nb2_alpha: number;
  nb2_aic: number;
  irr_por_100mm: number;
  irr_ci95: string;
  p_valor_hac: number;
  phi_logY_lag1: TypedMetric<number>;
  ljungbox_lag6_p: number;
  ljungbox_lag12_p: number;
}

export interface LaboratoryData {
  scientific_framing: {
    pergunta_cientifica: string;
    hipotese: string;
    dados_utilizados: string;
    desenho_analitico: string;
    metodo_estatistico: string;
    resultado_observado: string;
    diagnosticos_chave: string;
    limitacoes: string;
    interpretacao_permitida: string;
  };
  editorial_contrast: { shows: string[]; does_not_prove: string[] };
  guardrails: string[];
  belem_time_series_diagnostics: {
    n_total_aih_months: number;
    n_climate_kw05: number;
    n_climate_kw08_ext: number;
    missing_climate_months_kw05: string[];
    ols_trend_seasonality_log_r2: number;
    trend_slope_log_per_month: number;
    pos2022_step_log: number;
    adf_log_orig_stat: number;
    adf_log_orig_p: number;
    adf_log_resid_stat: number;
    adf_log_resid_p: number;
    ljungbox_log_orig_lag6_p: number;
    ljungbox_log_orig_lag12_p: number;
    ljungbox_log_resid_lag6_p: number;
    ljungbox_log_resid_lag12_p: number;
    source_artifact: string;
  };
  lag_analysis: LaboratoryLagRow[];
  nb2_explanatory_models: LaboratoryNb2ExplanatoryRow[];
  nb2_stability_grid: {
    summary: {
      total_models_evaluated: number;
      models_p_ge_005: number;
      models_p_lt_005_uncorrected: number;
      irr_min: number;
      irr_max: number;
      min_p_valor_hac: number;
      top5_influential_months: Array<{
        ano_mes: string;
        aih: number;
        cooks_d: number;
        hat: number;
        resid_deviance: number;
      }>;
      nickell_hurwicz_note: string;
      source_artifact: string;
    };
    models: LaboratoryNb2StabilityRow[];
  };
  diagnostics_guide: Array<{
    id: string;
    title: string;
    what_it_evaluates: string;
    why_it_matters: string;
    observed_result: string;
    interpretation_criterion: string;
    limitation: string;
    source_artifact: string;
    m8_anchor: string;
  }>;
  loo_sensitivity: {
    power_diagnostics: {
      n8_alpha05: {
        min_abs_spearman_p05: number;
        power_at_rho_0_30: number;
        power_at_rho_0_50: number;
        power_at_rho_0_70: number;
      };
      n5_alpha05: {
        min_abs_spearman_p05: number;
        power_at_rho_0_30: number;
        power_at_rho_0_50: number;
        power_at_rho_0_70: number;
      };
    };
    pair_summaries: Array<{
      indicador: string;
      ano_taxa: number;
      tipo_taxa: string;
      n: number;
      spearman_rho: number;
      spearman_p: number;
      pearson_r: number;
      loo_rho_min: number;
      loo_rho_max: number;
      loo_sign_flip: boolean;
      most_influential_municipality: string;
      max_abs_delta_rho: number;
    }>;
    exclusions: Array<{
      indicador_saneamento: string;
      ano_desfecho: number;
      tipo_taxa: string;
      n_total: number;
      municipio_removido: string;
      cod_ibge_7_removido: string;
      rho_amostra_completa: number;
      p_amostra_completa: number;
      rho_sem_municipio: number;
      p_sem_municipio: number;
      delta_rho_loo: number;
      inversao_sinal: boolean;
    }>;
    source_artifact: string;
  };
  non_executed_designs: string[];
}

export type EvidenceNatureB1 =
  | "integridade_de_dados"
  | "evidencia_estatistica"
  | "evidencia_epidemiologica"
  | "evidencia_territorial"
  | "limitacao_metodologica"
  | "hipotese_nao_validada";

export interface EvidenceData {
  editorial_contrast: { shows: string[]; does_not_prove: string[] };
  separation_rule: string;
  citation_guardrail: string;
  evidence_matrix: Array<{
    id: string;
    eixo_analitico: string;
    natureza_b1: EvidenceNatureB1;
    categoria_original_kw08: string;
    classificacao: string;
    epistemic_level: EpistemicLevel;
    escopo: string;
    fonte: string;
    dataset_origem: string;
    variaveis: string;
    metodo: string;
    resultado_observado: string;
    justificativa_kw08_3: string;
    limitacao: string;
    module_link: string;
  }>;
  scientific_protocols: Array<{
    id: string;
    titulo: string;
    pergunta: string;
    hipotese: string;
    unidade_analise: string;
    variaveis: string;
    metodo: string;
    pressupostos: string;
    resultado_disponivel: string;
    inferencia_permitida: string;
    proibicao_metodologica: string;
    limitacoes: string;
    epistemic_level: EpistemicLevel;
    related_module_path: string;
    source_artifact: string;
  }>;
  glossary: Array<{
    termo: string;
    definicao: string;
    exemplo_rmb: string;
    fonte: string;
    module_path: string;
  }>;
  citation_sources: Array<{
    id: string;
    instituicao: string;
    nome_fonte: string;
    identificador_conjunto: string;
    periodo: string;
    data_acesso: TypedMetric<string>;
    url_oficial: TypedMetric<string>;
    versao_artefato: string;
    referencia_metodologica: string;
    limitacao_principal: string;
  }>;
}
