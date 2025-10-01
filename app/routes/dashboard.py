'''// backend/routes/dashboard.js
import express from "express";
import pool from "../db.js"; // make sure pool is correctly exported from db.js

const router = express.Router();

// GET /dashboard/metrics?role=admin&user_id=1
router.get("/metrics", async (req, res) => {
  try {
    const { role, user_id } = req.query;

    if (!role || !user_id) {
      return res.status(400).json({ message: "role and user_id are required" });
    }

    // Total Leads = total students
    const totalLeadsResult = await pool.query(
      `SELECT COUNT(*) AS total FROM users WHERE role='student'`
    );
    const totalLeads = parseInt(totalLeadsResult.rows[0].total);

    // Overall Enrolled = total enrollments
    const overallEnrolledResult = await pool.query(
      `SELECT COUNT(*) AS total FROM enrollments`
    );
    const overallEnrolled = parseInt(overallEnrolledResult.rows[0].total);

    // Courses Taken
    let coursesTaken = 0;
    if (role === "admin") {
      const coursesTakenResult = await pool.query(
        `SELECT COUNT(*) AS total FROM courses WHERE admin_id=$1`,
        [user_id]
      );
      coursesTaken = parseInt(coursesTakenResult.rows[0].total);
    } else {
      const coursesTakenResult = await pool.query(
        `SELECT COUNT(*) AS total FROM enrollments WHERE user_id=$1`,
        [user_id]
      );
      coursesTaken = parseInt(coursesTakenResult.rows[0].total);
    }

    // Available Courses = total courses
    const availableCoursesResult = await pool.query(
      `SELECT COUNT(*) AS total FROM courses`
    );
    const availableCourses = parseInt(availableCoursesResult.rows[0].total);

    res.json({
      total_leads: totalLeads,
      overall_enrolled: overallEnrolled,
      courses_taken: coursesTaken,
      available_courses: availableCourses
    });
  } catch (err) {
    console.error("Dashboard metrics error:", err);
    res.status(500).json({ message: "Error fetching dashboard metrics" });
  }
});

export default router;
'''
