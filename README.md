# SewCAD-Zim - Desktop CAD for Zimbabwean Tailors

> Desktop CAD that turns body measurements into printable sewing patterns for Zimbabwean tailors.

SewCAD is a desktop application that helps tailors in Zimbabwe generate accurate sewing patterns from client body measurements, instead of drafting by hand on brown paper.

A tailor enters a client's measurements once, selects a style - Bodice, Trouser, Dress or Shirt - and SewCAD instantly generates a precise, printable pattern with correct seam allowances.

It also manages clients, measurement history, fabric stock, and orders in one place, so a small tailoring shop can work faster, waste less fabric, and keep professional records.

---

## ✨ Features

- **Enter Measurements:** Bust, waist, hip, shoulder, arm length, inseam
- **Generate Patterns:** Bodice, Trouser, Dress, Shirt with one click
- **Edit with Bézier Curves:** Drag points to adjust fit
- **Add Seam Allowance:** Automatic 1.5cm, adjustable per piece
- **Manage Clients:** Full client list + measurement history over time
- **Manage Fabrics:** Track fabric type, colour, width, price and stock
- **Manage Projects / Orders:** Draft → Cutting → Sewing → Done, with due date and cost
- **Export & Print:** Print pattern pieces to A4 / A0

## 🛠️ Tech Stack

- **Language:** Java 21
- **Desktop UI:** JavaFX
- **Backend:** Spring Boot (REST API)
- **Database:** PostgreSQL
- **Pattern Engine:** Custom Bézier curve generator (SVG / JavaFX Canvas)
- **Build Tool:** Maven
- **Testing:** JUnit 5 + Mockito

## 📁 Project Structure
SewCAD-Zim/
├── backend/          -> Spring Boot API + PostgreSQL
├── frontend/         -> JavaFX Desktop App
├── docs/             -> ER Diagram, SQL, Dissertation Chapter 3
└── README.md
