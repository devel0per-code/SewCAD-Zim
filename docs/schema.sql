CREATE TABLE users (user_id SERIAL PRIMARY KEY, name VARCHAR(100) NOT NULL, email VARCHAR(150) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL, shop_name VARCHAR(100), created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE clients (client_id SERIAL PRIMARY KEY, user_id INT REFERENCES users ON DELETE CASCADE,
  full_name VARCHAR(100) NOT NULL, phone VARCHAR(20), notes TEXT);
CREATE TABLE measurement_profiles (profile_id SERIAL PRIMARY KEY,
  client_id INT NOT NULL REFERENCES clients ON DELETE CASCADE,
  bust NUMERIC(5,1), waist NUMERIC(5,1), hip NUMERIC(5,1), shoulder NUMERIC(5,1), neck NUMERIC(5,1),
  back_length NUMERIC(5,1), arm_length NUMERIC(5,1), inseam NUMERIC(5,1),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE patterns (pattern_id SERIAL PRIMARY KEY, user_id INT REFERENCES users ON DELETE CASCADE,
  profile_id INT REFERENCES measurement_profiles ON DELETE SET NULL, pattern_name VARCHAR(100) NOT NULL,
  pattern_type VARCHAR(20), created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE pattern_pieces (piece_id SERIAL PRIMARY KEY, pattern_id INT REFERENCES patterns ON DELETE CASCADE,
  piece_name VARCHAR(50) NOT NULL, bezier_points JSONB, seam_allowance NUMERIC(4,1) DEFAULT 1.5);
CREATE TABLE fabrics (fabric_id SERIAL PRIMARY KEY, user_id INT REFERENCES users ON DELETE CASCADE,
  fabric_name VARCHAR(100) NOT NULL, fabric_type VARCHAR(50), colour VARCHAR(30), width_cm NUMERIC(5,1),
  price_per_metre NUMERIC(8,2), stock_metres NUMERIC(8,2) DEFAULT 0);
CREATE TABLE projects (project_id SERIAL PRIMARY KEY, client_id INT REFERENCES clients ON DELETE CASCADE,
  pattern_id INT REFERENCES patterns, fabric_id INT REFERENCES fabrics,
  status VARCHAR(20) DEFAULT 'Draft' CHECK (status IN ('Draft','Cutting','Sewing','Done')),
  due_date DATE, total_cost NUMERIC(10,2));
