// backend/routes/Enrollment.js
import express from "express";
import pool from "../db.js";

const router = express.Router();

// Enroll user into a course
// backend/routes/enrollment.js
router.post("/enroll", async (req, res) => {
  try {
    const { user_id, course_id, first_name, last_name, dob, contact_number, address } = req.body;

    if (!user_id || !course_id) {
      return res.status(400).json({ message: "User ID and Course ID are required" });
    }

    const result = await pool.query(
      `INSERT INTO enrollments 
       (user_id, course_id, first_name, last_name, dob, contact_number, address) 
       VALUES ($1, $2, $3, $4, $5, $6, $7) 
       RETURNING *`,
      [user_id, course_id, first_name, last_name, dob, contact_number, address]
    );

    res.status(201).json({ message: "Enrollment successful", enrollment: result.rows[0] });
  } catch (error) {
    console.error(error);
    res.status(500).json({ message: "Error enrolling user" });
  }
});

// Get enrolled courses for a user
router.get("/user/:id", async (req, res) => {
  try {
    const { id } = req.params;

    const result = await pool.query(
      `SELECT e.id, c.title, c.description, e.enrolled_at
       FROM enrollments e
       JOIN courses c ON e.course_id = c.id
       WHERE e.user_id = $1`,
      [id]
    );

    res.json(result.rows);
  } catch (error) {
    console.error(error);
    res.status(500).json({ message: "Error fetching enrolled courses" });
  }
});

export default router;
