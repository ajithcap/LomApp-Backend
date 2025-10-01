// backend/db.js
import pkg from "pg";
const { Pool } = pkg;

const pool = new Pool({
  user: "postgres",
  host: "localhost",
  database: "lms",
  password: "ajith123",
  port: 5432,
});

export default pool;
