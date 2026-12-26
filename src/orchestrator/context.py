from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import pandas as pd
from theus.context import BaseGlobalContext, BaseDomainContext, BaseSystemContext

@dataclass
class ExperimentRun:
    """Lưu trữ thông tin về một lần chạy mô phỏng duy nhất."""
    run_id: int
    seed: int
    parameters: Dict[str, Any]
    output_csv_path: str = ""
    status: str = "PENDING"  # PENDING, RUNNING, COMPLETED, FAILED
    result_data: pd.DataFrame = field(default_factory=pd.DataFrame, compare=False)

@dataclass
class ExperimentDefinition:
    """Lưu trữ cấu hình cho một thử nghiệm, bao gồm nhiều lần chạy."""
    name: str
    runs: int
    episodes_per_run: int
    parameters: Dict[str, Any]
    list_of_runs: List[ExperimentRun] = field(default_factory=list)
    aggregated_data: pd.DataFrame = field(default_factory=pd.DataFrame, compare=False)
    log_level: str = "info"
    
    # Runtime State (Explicit persistence)
    runner: Any = field(default=None, repr=False, compare=False)

@dataclass
class OrchestratorGlobalContext(BaseGlobalContext):
    """
    Global Context cho lớp Orchestration.
    Chứa các tham số đầu vào từ CLI (Immutable).
    """
    config_path: str
    cli_log_level: Optional[str] = None
    settings_override: Optional[str] = None
    log_level: str = "info" # Added for initialization phase logging

    def __getitem__(self, item):
        return getattr(self, item)
        
    def __setitem__(self, key, value):
        setattr(self, key, value)

@dataclass
class OrchestratorDomainContext(BaseDomainContext):
    """
    Domain Context cho lớp Orchestration.
    Chứa trạng thái tiến trình chạy thử nghiệm (Mutable).
    """
    # Config loaded from file
    raw_config: Dict[str, Any] = field(default_factory=dict)
    output_dir: str = "results"
    
    # State
    experiments: List[ExperimentDefinition] = field(default_factory=list)
    active_experiment_idx: int = 0
    active_experiment_episode_idx: int = 0  # Explicit POP State for Episode Count
    
    # --- Control Signals (Tokio Signal Hub Bridge) ---
    sig_experiment_active_idx: int = 0
    sig_total_experiments: int = 0
    sig_episode_counter: int = 0
    sig_max_episodes: int = 0
    
    # Sleep Cycle Signals
    sig_sleep_step: int = 0
    sig_sleep_duration: int = 0
    
    # Run Metrics (Exposed to Dashboard)
    metrics: Dict[str, Any] = field(default_factory=dict)
    
    # Persistent Metrics History (POP Architecture)
    metrics_history: List[Dict[str, Any]] = field(default_factory=list)
    
    # Results
    analysis_summary: Dict[str, str] = field(default_factory=dict)
    final_report: str = ""
    
    # Runtime
    effective_log_level: str = "info"
    event_bus: Optional[Any] = field(default=None, compare=False)  # Reference to SignalBus

    def __getitem__(self, item):
        return getattr(self, item)
        
    def __setitem__(self, key, value):
        setattr(self, key, value)

@dataclass
class OrchestratorSystemContext(BaseSystemContext):
    """
    Wrapper System Context cho lớp Orchestration.
    """
    global_ctx: Optional[OrchestratorGlobalContext] = None
    domain_ctx: Optional[OrchestratorDomainContext] = None

    # [INC-031 TRUE FIX] BaseSystemContext declares `domain: Optional[BaseDomainContext] = None`
    # but this class is always instantiated with `domain_ctx=...` (not `domain=...`).
    # As a result, `ctx.domain` was always None, causing every process that reads
    # `getattr(ctx.domain, 'active_experiment_episode_idx', 0)` to return 0.
    # This property makes `ctx.domain` an alias for `ctx.domain_ctx` so all
    # existing process code works without change.
    @property
    def domain(self) -> Optional[OrchestratorDomainContext]:  # type: ignore[override]
        return self.domain_ctx

    @domain.setter
    def domain(self, value: Optional[OrchestratorDomainContext]) -> None:
        self.domain_ctx = value

    @property
    def log_level(self) -> str:
        return self.domain_ctx.effective_log_level

    @log_level.setter
    def log_level(self, value: str):
        self.domain_ctx.effective_log_level = value

    def to_dict(self) -> dict:
        """Serialize for Rust Core Compatibility, coercing ctx keys down to expected base names"""
        base = super().to_dict()
        if self.domain_ctx:
            base['domain'] = self.domain_ctx.to_dict() if hasattr(self.domain_ctx, 'to_dict') else self.domain_ctx
        if self.global_ctx:
            base['global'] = self.global_ctx.to_dict() if hasattr(self.global_ctx, 'to_dict') else self.global_ctx
        return base

