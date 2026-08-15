-- Create gratitude_journal table
CREATE TABLE IF NOT EXISTS gratitude_journal (
    id INT AUTO_INCREMENT PRIMARY KEY,
    uid INT NOT NULL,
    date DATE NOT NULL,
    entry_text TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY unique_user_date (uid, date),
    FOREIGN KEY (uid) REFERENCES users(uid) ON DELETE CASCADE,
    INDEX idx_uid_date (uid, date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Add constraint to limit entry_text to 2500 characters
-- Note: TEXT type in MySQL can hold up to 65,535 characters, 
-- but we'll enforce the 2500 limit in the application layer