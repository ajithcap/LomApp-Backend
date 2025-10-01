import express from "express";
import bodyParser from "body-parser";
import cors from "cors";
import enrollmentRoutes from "./routes/enrollment.js";


const app = express();
app.use(cors());
app.use(bodyParser.json());

// API Routes
app.use("/api/enrollments", enrollmentRoutes);

// Start server
app.listen(5000, () => {
  console.log("Server running on http://localhost:5000");
});

