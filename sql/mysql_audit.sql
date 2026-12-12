USE enviropulse_audit;

CREATE TABLE IF NOT EXISTS pipeline_runs(
    run_id INT AUTO_INCREMENT PRIMARY KEY,
    run_timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    records_extracted INT NOT NULL,
    records_loaded INT NOT NULL,
    records_rejected INT NOT NULL,
    status VARCHAR(20) NOT NULL
);