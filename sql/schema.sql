create table if not exists raw_market_data (
    id bigserial primary key,
    trading_day_id varchar(8) not null,
    data_version varchar(20) not null,
    field_name text not null,
    raw_value text,
    raw_content jsonb,
    source_name text not null,
    source_url text,
    fetched_at timestamptz not null,
    fetch_status text not null,
    error text
);

create table if not exists clean_market_data (
    trading_day_id varchar(8) not null,
    data_version varchar(20) not null,
    field_name text not null,
    value_text text,
    value_numeric numeric,
    unit text,
    data_as_of timestamptz,
    verification_status text not null,
    source_confidence integer not null check (source_confidence between 0 and 100),
    data_source_version text not null,
    source_conflict boolean not null default false,
    conflict_reason text,
    retry_path jsonb not null default '[]',
    reason_for_partial text,
    updated_at timestamptz not null default now(),
    primary key (trading_day_id, data_version, field_name)
);

create table if not exists daily_forecast (
    trading_day_id varchar(8) primary key,
    created_at timestamptz not null,
    market_regime text,
    regime_confidence numeric,
    transition_probability numeric,
    risk_on_off_score numeric,
    event_score numeric,
    opening_forecast jsonb,
    forecast_0930 jsonb,
    forecast_1100 jsonb,
    close_forecast jsonb,
    scenarios jsonb,
    sectors jsonb,
    stocks jsonb,
    factor_snapshot jsonb,
    confidence numeric,
    model_version text not null,
    data_source_version text,
    locked boolean not null default true
);

create table if not exists intraday_snapshot (
    trading_day_id varchar(8) not null,
    snapshot_time timestamptz not null,
    taiex numeric,
    otc numeric,
    turnover numeric,
    advance_count integer,
    decline_count integer,
    sector_heat jsonb,
    primary key (trading_day_id, snapshot_time)
);

create table if not exists daily_review (
    trading_day_id varchar(8) primary key,
    created_at timestamptz not null default now(),
    actual_regime text,
    regime_hit text,
    opening_hit text,
    hit_0930 text,
    hit_1100 text,
    close_hit text,
    largest_success text,
    largest_failure text,
    attribution jsonb,
    data_quality_impact jsonb,
    successful_pattern jsonb,
    failed_pattern jsonb
);

create table if not exists night_chip (
    trading_day_id varchar(8) primary key,
    created_at timestamptz not null default now(),
    foreign_cash numeric,
    trust_cash numeric,
    dealer_cash numeric,
    foreign_futures_net numeric,
    pcr_volume numeric,
    pcr_oi numeric,
    call_oi numeric,
    put_oi numeric,
    margin_balance numeric,
    short_balance numeric,
    chip_signal_score numeric,
    source_quality jsonb
);

create table if not exists source_health (
    id bigserial primary key,
    run_time timestamptz not null,
    source_name text not null,
    field_name text not null,
    success boolean not null,
    latency_ms integer,
    verification_status text,
    reason_for_partial text,
    html_structure_changed boolean not null default false
);

create table if not exists model_weight (
    model_version text not null,
    market_regime text not null,
    factor_name text not null,
    current_weight numeric not null,
    previous_weight numeric,
    proposed_weight numeric,
    effective_date date,
    reason text,
    backtest_result jsonb,
    rollback_version text,
    primary key (model_version, market_regime, factor_name)
);
