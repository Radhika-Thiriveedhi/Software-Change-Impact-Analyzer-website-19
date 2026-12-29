-- ImpactScope SQLite Database Schema
-- Stores projects, scanned files, AST symbols, dependencies, analyses, diffs, impacts, risks, and reports.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    slug TEXT NOT NULL,
    description TEXT DEFAULT '',
    version_label TEXT DEFAULT 'v1.0',
    source_type TEXT DEFAULT 'zip',
    root_path TEXT NOT NULL,
    file_count INTEGER DEFAULT 0,
    total_loc INTEGER DEFAULT 0,
    total_functions INTEGER DEFAULT 0,
    total_classes INTEGER DEFAULT 0,
    last_scanned_at TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS project_files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    file_name TEXT NOT NULL,
    relative_path TEXT NOT NULL,
    module_name TEXT NOT NULL,
    package_name TEXT DEFAULT '',
    line_count INTEGER DEFAULT 0,
    code_lines INTEGER DEFAULT 0,
    comment_lines INTEGER DEFAULT 0,
    blank_lines INTEGER DEFAULT 0,
    file_size INTEGER DEFAULT 0,
    sha256_hash TEXT DEFAULT '',
    syntax_valid INTEGER NOT NULL DEFAULT 1,
    syntax_error TEXT DEFAULT '',
    complexity_score INTEGER DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
    UNIQUE(project_id, relative_path)
);

CREATE TABLE IF NOT EXISTS dependencies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    analysis_id INTEGER,
    source_file_id INTEGER NOT NULL,
    target_file_id INTEGER,
    source_path TEXT NOT NULL,
    target_path TEXT DEFAULT '',
    target_module TEXT NOT NULL,
    import_type TEXT NOT NULL DEFAULT 'import',
    imported_names TEXT DEFAULT '[]',
    line_number INTEGER DEFAULT 1,
    scope_type TEXT DEFAULT 'module',
    is_local INTEGER NOT NULL DEFAULT 0,
    is_resolved INTEGER NOT NULL DEFAULT 0,
    is_stdlib INTEGER NOT NULL DEFAULT 0,
    is_circular INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
    FOREIGN KEY (source_file_id) REFERENCES project_files(id) ON DELETE CASCADE,
    FOREIGN KEY (target_file_id) REFERENCES project_files(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS functions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    file_id INTEGER NOT NULL,
    class_name TEXT DEFAULT '',
    name TEXT NOT NULL,
    qualified_name TEXT NOT NULL,
    line_start INTEGER DEFAULT 1,
    line_end INTEGER DEFAULT 1,
    parameters TEXT DEFAULT '[]',
    calls TEXT DEFAULT '[]',
    decorators TEXT DEFAULT '[]',
    complexity INTEGER DEFAULT 1,
    is_method INTEGER NOT NULL DEFAULT 0,
    is_async INTEGER NOT NULL DEFAULT 0,
    docstring TEXT DEFAULT '',
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
    FOREIGN KEY (file_id) REFERENCES project_files(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS classes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    file_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    base_classes TEXT DEFAULT '[]',
    decorators TEXT DEFAULT '[]',
    line_start INTEGER DEFAULT 1,
    line_end INTEGER DEFAULT 1,
    method_count INTEGER DEFAULT 0,
    docstring TEXT DEFAULT '',
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
    FOREIGN KEY (file_id) REFERENCES project_files(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    analysis_type TEXT NOT NULL DEFAULT 'full_scan',
    status TEXT NOT NULL DEFAULT 'completed',
    target_file TEXT DEFAULT '',
    total_files INTEGER DEFAULT 0,
    total_dependencies INTEGER DEFAULT 0,
    local_dependencies INTEGER DEFAULT 0,
    external_dependencies INTEGER DEFAULT 0,
    total_functions INTEGER DEFAULT 0,
    total_classes INTEGER DEFAULT 0,
    circular_count INTEGER DEFAULT 0,
    high_risk_count INTEGER DEFAULT 0,
    avg_risk_score REAL DEFAULT 0.0,
    max_risk_score REAL DEFAULT 0.0,
    summary_json TEXT DEFAULT '{}',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS changes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id INTEGER,
    base_project_id INTEGER NOT NULL,
    target_project_id INTEGER NOT NULL,
    file_path TEXT NOT NULL,
    change_type TEXT NOT NULL,
    added_lines INTEGER DEFAULT 0,
    deleted_lines INTEGER DEFAULT 0,
    diff_summary TEXT DEFAULT '',
    diff_patch TEXT DEFAULT '',
    function_diff_json TEXT DEFAULT '{}',
    import_diff_json TEXT DEFAULT '{}',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (analysis_id) REFERENCES analyses(id) ON DELETE CASCADE,
    FOREIGN KEY (base_project_id) REFERENCES projects(id) ON DELETE CASCADE,
    FOREIGN KEY (target_project_id) REFERENCES projects(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS impact_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id INTEGER,
    project_id INTEGER NOT NULL,
    target_file_path TEXT NOT NULL,
    affected_file_path TEXT NOT NULL,
    impact_level TEXT NOT NULL,
    distance INTEGER NOT NULL DEFAULT 1,
    propagation_path TEXT DEFAULT '[]',
    affected_functions TEXT DEFAULT '[]',
    confidence TEXT DEFAULT 'medium',
    reason TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (analysis_id) REFERENCES analyses(id) ON DELETE CASCADE,
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS risk_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id INTEGER,
    project_id INTEGER NOT NULL,
    file_path TEXT NOT NULL,
    risk_score REAL NOT NULL DEFAULT 0.0,
    risk_level TEXT NOT NULL DEFAULT 'Low',
    fan_in INTEGER DEFAULT 0,
    fan_out INTEGER DEFAULT 0,
    complexity_score INTEGER DEFAULT 1,
    cycle_involvement INTEGER DEFAULT 0,
    change_frequency INTEGER DEFAULT 0,
    factors_json TEXT DEFAULT '{}',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (analysis_id) REFERENCES analyses(id) ON DELETE CASCADE,
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    analysis_id INTEGER,
    title TEXT NOT NULL,
    report_type TEXT NOT NULL DEFAULT 'impact_pdf',
    file_path TEXT NOT NULL,
    file_size INTEGER DEFAULT 0,
    summary_text TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
    FOREIGN KEY (analysis_id) REFERENCES analyses(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_files_project ON project_files(project_id);
CREATE INDEX IF NOT EXISTS idx_deps_project ON dependencies(project_id);
CREATE INDEX IF NOT EXISTS idx_deps_source ON dependencies(source_file_id);
CREATE INDEX IF NOT EXISTS idx_deps_target ON dependencies(target_file_id);
CREATE INDEX IF NOT EXISTS idx_funcs_project ON functions(project_id);
CREATE INDEX IF NOT EXISTS idx_classes_project ON classes(project_id);
CREATE INDEX IF NOT EXISTS idx_analyses_project ON analyses(project_id);
CREATE INDEX IF NOT EXISTS idx_impact_project ON impact_results(project_id);
CREATE INDEX IF NOT EXISTS idx_risk_project ON risk_results(project_id);
CREATE INDEX IF NOT EXISTS idx_reports_project ON reports(project_id);
