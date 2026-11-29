-- 1. How many people are listed in each roster?
SELECT 'Admin' AS roster, COUNT(*) AS people FROM Admin
UNION ALL SELECT 'Coaches', COUNT(*) FROM Coaches
UNION ALL SELECT 'Staff', COUNT(*) FROM Staff
UNION ALL SELECT 'Student Managers', COUNT(*) FROM "Student Managers"
UNION ALL SELECT 'Student Workers', COUNT(*) FROM "Student Workers"
UNION ALL SELECT 'Players', COUNT(*) FROM Players
ORDER BY roster;

-- 2. Which three players have the largest NIL amounts?
SELECT Name, Position, NIL
FROM Players
ORDER BY NIL DESC, Student_ID
LIMIT 3;

-- 3. How many redshirt players are in each phase?
SELECT Phase, COUNT(*) AS redshirts
FROM Players
WHERE Redshirt = 'Yes'
GROUP BY Phase
ORDER BY Phase;

-- 4. What is the total salary for each full-time employee group?
SELECT 'Admin' AS employee_group, SUM(Salary) AS payroll FROM Admin
UNION ALL SELECT 'Coaches', SUM(Salary) FROM Coaches
UNION ALL SELECT 'Staff', SUM(Salary) FROM Staff
ORDER BY employee_group;

-- 5. How do average hourly wages compare for new and returning students?
WITH wages AS (
    SELECT 'Manager' AS role, Year, m."Hourly Salary" AS wage FROM "Student Managers" AS m
    UNION ALL
    SELECT 'Worker', Year, w."Hourly Salary" FROM "Student Workers" AS w
)
SELECT role, Year, ROUND(AVG(wage), 2) AS avg_hourly_wage
FROM wages
GROUP BY role, Year
ORDER BY role, Year;
