CREATE TABLE raw_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    event_id INT,
    level VARCHAR(20),
    source VARCHAR(100),
    timestamp DATETIME,
    message TEXT
);

CREATE TABLE patterns (
    id INT AUTO_INCREMENT PRIMARY KEY,
    pattern VARCHAR(255),
    frequency INT
);

CREATE TABLE predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    event_id INT,
    prediction_type VARCHAR(50),
    predicted_label VARCHAR(50),
    probability FLOAT,
    timestamp DATETIME
);

CREATE TABLE alerts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    alert_type VARCHAR(50),
    description TEXT,
    timestamp DATETIME
);
