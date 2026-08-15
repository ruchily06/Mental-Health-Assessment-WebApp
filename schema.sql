-- Table 1: USERS
CREATE TABLE users (
    uid INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    moodle_id VARCHAR(50) UNIQUE,
    dob DATE NOT NULL,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    INDEX idx_username (username),
    INDEX idx_email (email)
);

-- Table 2: MOODS
CREATE TABLE moods (
    mood_id INT PRIMARY KEY AUTO_INCREMENT,
    uid INT NOT NULL,
    date DATE NOT NULL,
    mood_value INT NOT NULL CHECK (mood_value BETWEEN 1 AND 5),
    note VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (uid) REFERENCES users(uid) ON DELETE CASCADE,
    UNIQUE KEY unique_user_date (uid, date),
    INDEX idx_uid_date (uid, date)
);

-- Table 3: DASS
CREATE TABLE dass (
    dass_id INT PRIMARY KEY AUTO_INCREMENT,
    uid INT NOT NULL,
    depression_score INT NOT NULL,
    anxiety_score INT NOT NULL,
    stress_score INT NOT NULL,
    test_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (uid) REFERENCES users(uid) ON DELETE CASCADE,
    INDEX idx_uid_date (uid, test_date)
);

-- Table 4: MOOD_CATEGORIES
CREATE TABLE mood_categories (
    mood_value INT PRIMARY KEY,
    mood_label VARCHAR(20) NOT NULL,
    mood_description VARCHAR(100),
    color_code VARCHAR(7)
);

INSERT INTO mood_categories VALUES
(1, 'Very Poor', 'Feeling very low or distressed', '#FF4444'),
(2, 'Poor', 'Feeling down or struggling', '#FFA500'),
(3, 'Neutral', 'Feeling okay', '#FFD700'),
(4, 'Good', 'Feeling positive', '#90EE90'),
(5, 'Very Good', 'Feeling great', '#00C851');