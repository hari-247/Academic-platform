// Sample data for demo purposes

export const sampleSubjects = [
  {
    id: "sub_001",
    code: "MA201",
    name: "Engineering Mathematics III",
    semester: 3,
    department: "Computer Science",
    staff_id: "staff_001",
    units: [
      { name: "UNIT 1", title: "Linear Algebra", portions: ["Matrices", "Eigenvalues", "Eigenvectors"], co: ["CO1"] },
      { name: "UNIT 2", title: "Differential Calculus", portions: ["Partial Derivatives", "Maxima & Minima"], co: ["CO2"] },
      { name: "UNIT 3", title: "Integral Calculus", portions: ["Double Integrals", "Triple Integrals"], co: ["CO3"] },
      { name: "UNIT 4", title: "Complex Analysis", portions: ["Analytic Functions", "Cauchy's Theorem"], co: ["CO4"] },
      { name: "UNIT 5", title: "Probability", portions: ["Random Variables", "Distributions"], co: ["CO5"] },
    ],
    co_map: {
      CO1: "Apply matrix operations and eigenvalue decomposition",
      CO2: "Solve differential calculus problems",
      CO3: "Evaluate multiple integrals",
      CO4: "Analyze complex functions",
      CO5: "Apply probability distributions",
    },
  },
  {
    id: "sub_002",
    code: "CS301",
    name: "Data Structures & Algorithms",
    semester: 3,
    department: "Computer Science",
    staff_id: "staff_001",
    units: [
      { name: "UNIT 1", title: "Arrays & Linked Lists", portions: ["Arrays", "Singly LL", "Doubly LL"], co: ["CO1"] },
      { name: "UNIT 2", title: "Stacks & Queues", portions: ["Stack", "Queue", "Deque"], co: ["CO2"] },
      { name: "UNIT 3", title: "Trees", portions: ["BST", "AVL", "B-Trees"], co: ["CO3"] },
      { name: "UNIT 4", title: "Graphs", portions: ["BFS", "DFS", "Shortest Path"], co: ["CO4"] },
      { name: "UNIT 5", title: "Sorting & Searching", portions: ["QuickSort", "MergeSort", "Hashing"], co: ["CO5"] },
    ],
    co_map: {
      CO1: "Implement linear data structures",
      CO2: "Apply stack and queue operations",
      CO3: "Design tree-based solutions",
      CO4: "Solve graph problems",
      CO5: "Analyze sorting algorithms",
    },
  },
  {
    id: "sub_003",
    code: "CS302",
    name: "Database Management Systems",
    semester: 3,
    department: "Computer Science",
    staff_id: "staff_001",
    units: [
      { name: "UNIT 1", title: "ER Model", portions: ["Entities", "Relationships", "ER Diagrams"], co: ["CO1"] },
      { name: "UNIT 2", title: "Relational Model", portions: ["Keys", "Normalization"], co: ["CO2"] },
      { name: "UNIT 3", title: "SQL", portions: ["DDL", "DML", "Joins"], co: ["CO3"] },
      { name: "UNIT 4", title: "Transactions", portions: ["ACID", "Concurrency Control"], co: ["CO4"] },
      { name: "UNIT 5", title: "Indexing", portions: ["B+ Trees", "Hashing"], co: ["CO5"] },
    ],
    co_map: {
      CO1: "Design ER models",
      CO2: "Normalize relational schemas",
      CO3: "Write complex SQL queries",
      CO4: "Manage database transactions",
      CO5: "Implement indexing strategies",
    },
  },
];

export const sampleStudents = [
  { id: "stu_001", roll_no: "21CS001", name: "Arjun Sharma", username: "arjun.s", subject_codes: ["MA201", "CS301", "CS302"] },
  { id: "stu_002", roll_no: "21CS002", name: "Priya Nair", username: "priya.n", subject_codes: ["MA201", "CS301", "CS302"] },
  { id: "stu_003", roll_no: "21CS003", name: "Rahul Verma", username: "rahul.v", subject_codes: ["MA201", "CS301", "CS302"] },
  { id: "stu_004", roll_no: "21CS004", name: "Sneha Patel", username: "sneha.p", subject_codes: ["MA201", "CS301"] },
  { id: "stu_005", roll_no: "21CS005", name: "Karthik Iyer", username: "karthik.i", subject_codes: ["MA201", "CS301", "CS302"] },
  { id: "stu_006", roll_no: "21CS006", name: "Divya Reddy", username: "divya.r", subject_codes: ["MA201", "CS302"] },
  { id: "stu_007", roll_no: "21CS007", name: "Aditya Kumar", username: "aditya.k", subject_codes: ["MA201", "CS301", "CS302"] },
  { id: "stu_008", roll_no: "21CS008", name: "Meera Joshi", username: "meera.j", subject_codes: ["CS301", "CS302"] },
  { id: "stu_009", roll_no: "21CS009", name: "Vikram Singh", username: "vikram.s", subject_codes: ["MA201", "CS301"] },
  { id: "stu_010", roll_no: "21CS010", name: "Ananya Das", username: "ananya.d", subject_codes: ["MA201", "CS301", "CS302"] },
];

export const samplePreCATSessions = [
  { id: "pc_001", subject_id: "sub_001", student_id: "stu_001", cycle: "CAT1", status: "completed", score: 72, total: 100, co_scores: { CO1: 18, CO2: 15, CO3: 14, CO4: 12, CO5: 13 }, created_at: "2025-02-15T10:30:00Z" },
  { id: "pc_002", subject_id: "sub_001", student_id: "stu_002", cycle: "CAT1", status: "completed", score: 85, total: 100, co_scores: { CO1: 19, CO2: 17, CO3: 16, CO4: 17, CO5: 16 }, created_at: "2025-02-15T11:00:00Z" },
  { id: "pc_003", subject_id: "sub_001", student_id: "stu_003", cycle: "CAT1", status: "completed", score: 58, total: 100, co_scores: { CO1: 12, CO2: 13, CO3: 10, CO4: 11, CO5: 12 }, created_at: "2025-02-15T11:30:00Z" },
  { id: "pc_004", subject_id: "sub_002", student_id: "stu_001", cycle: "CAT1", status: "completed", score: 90, total: 100, co_scores: { CO1: 19, CO2: 18, CO3: 18, CO4: 17, CO5: 18 }, created_at: "2025-02-16T10:00:00Z" },
  { id: "pc_005", subject_id: "sub_001", student_id: "stu_004", cycle: "CAT1", status: "pending", score: 0, total: 100, co_scores: {}, created_at: "2025-02-17T09:00:00Z" },
  { id: "pc_006", subject_id: "sub_001", student_id: "stu_005", cycle: "CAT1", status: "completed", score: 65, total: 100, co_scores: { CO1: 14, CO2: 13, CO3: 12, CO4: 13, CO5: 13 }, created_at: "2025-02-15T14:00:00Z" },
];

export const sampleCATMarks = [
  { student_id: "stu_001", subject_id: "sub_001", cycle: "CAT1", co1: 17, co2: 14, co3: 16, co4: 13, co5: 15, total: 75 },
  { student_id: "stu_002", subject_id: "sub_001", cycle: "CAT1", co1: 19, co2: 18, co3: 17, co4: 16, co5: 17, total: 87 },
  { student_id: "stu_003", subject_id: "sub_001", cycle: "CAT1", co1: 10, co2: 11, co3: 9, co4: 8, co5: 10, total: 48 },
  { student_id: "stu_004", subject_id: "sub_001", cycle: "CAT1", co1: 15, co2: 14, co3: 13, co4: 12, co5: 14, total: 68 },
  { student_id: "stu_005", subject_id: "sub_001", cycle: "CAT1", co1: 13, co2: 12, co3: 11, co4: 10, co5: 12, total: 58 },
  { student_id: "stu_006", subject_id: "sub_001", cycle: "CAT1", co1: 16, co2: 15, co3: 14, co4: 14, co5: 15, total: 74 },
  { student_id: "stu_007", subject_id: "sub_001", cycle: "CAT1", co1: 18, co2: 17, co3: 16, co4: 15, co5: 16, total: 82 },
  { student_id: "stu_001", subject_id: "sub_002", cycle: "CAT1", co1: 19, co2: 18, co3: 17, co4: 18, co5: 19, total: 91 },
  { student_id: "stu_002", subject_id: "sub_002", cycle: "CAT1", co1: 17, co2: 16, co3: 15, co4: 14, co5: 16, total: 78 },
];

export const sampleRiskAnalyses = [
  { student_id: "stu_001", subject_id: "sub_001", cycle: "CAT1", status: "low-risk", precat_score: 72, cat_score: 75, gap: 3, weak_cos: [], analysis: "Student shows consistent performance across Pre-CAT and CAT assessments. Minor improvement observed in actual CAT." },
  { student_id: "stu_002", subject_id: "sub_001", cycle: "CAT1", status: "low-risk", precat_score: 85, cat_score: 87, gap: 2, weak_cos: [], analysis: "Excellent performance. Student exceeds expectations in all COs." },
  { student_id: "stu_003", subject_id: "sub_001", cycle: "CAT1", status: "high-risk", precat_score: 58, cat_score: 48, gap: -10, weak_cos: ["CO3", "CO4"], analysis: "Significant decline from Pre-CAT to CAT. Weak in Integral Calculus and Complex Analysis. Immediate intervention recommended." },
  { student_id: "stu_004", subject_id: "sub_001", cycle: "CAT1", status: "moderate-risk", precat_score: 0, cat_score: 68, gap: 0, weak_cos: ["CO4"], analysis: "Did not attempt Pre-CAT. CAT performance is moderate. Needs focus on Complex Analysis." },
  { student_id: "stu_005", subject_id: "sub_001", cycle: "CAT1", status: "high-risk", precat_score: 65, cat_score: 58, gap: -7, weak_cos: ["CO3", "CO4", "CO5"], analysis: "Declining performance trend. Multiple weak COs identified. Requires structured roadmap." },
  { student_id: "stu_006", subject_id: "sub_001", cycle: "CAT1", status: "low-risk", precat_score: 0, cat_score: 74, gap: 0, weak_cos: [], analysis: "Good CAT performance despite not taking Pre-CAT." },
  { student_id: "stu_007", subject_id: "sub_001", cycle: "CAT1", status: "low-risk", precat_score: 0, cat_score: 82, gap: 0, weak_cos: [], analysis: "Strong performance across all COs." },
];

export const sampleRecommendations = [
  {
    student_id: "stu_003",
    subject_id: "sub_001",
    co: "CO3",
    title: "Master Integration Techniques",
    description: "Focus on double and triple integrals with practice problems from past papers.",
    videos: [
      { title: "Double Integrals - Complete Guide", url: "https://youtube.com/watch?v=example1", channel: "3Blue1Brown" },
      { title: "Triple Integrals Made Easy", url: "https://youtube.com/watch?v=example2", channel: "Khan Academy" },
    ],
  },
  {
    student_id: "stu_003",
    subject_id: "sub_001",
    co: "CO4",
    title: "Complex Analysis Fundamentals",
    description: "Review analytic functions and Cauchy's integral theorem.",
    videos: [
      { title: "Complex Analysis Full Course", url: "https://youtube.com/watch?v=example3", channel: "MIT OpenCourseWare" },
    ],
  },
  {
    student_id: "stu_005",
    subject_id: "sub_001",
    co: "CO3",
    title: "Integration Practice Set",
    description: "Work through progressive difficulty problems on multiple integrals.",
    videos: [
      { title: "Calculus III - Multiple Integrals", url: "https://youtube.com/watch?v=example4", channel: "Professor Leonard" },
    ],
  },
];

export const samplePreCATQuestions = [
  {
    id: "q1",
    question: "Which of the following is the eigenvalue of the identity matrix I₃?",
    options: ["0", "1", "3", "-1"],
    correct: 1,
    co: "CO1",
    bloom_level: "Remember",
  },
  {
    id: "q2",
    question: "If A is a 3×3 matrix with det(A) = 0, then which statement is true?",
    options: ["A is invertible", "A has full rank", "A is singular", "All eigenvalues are non-zero"],
    correct: 2,
    co: "CO1",
    bloom_level: "Understand",
  },
  {
    id: "q3",
    question: "The partial derivative ∂/∂x (x²y + xy³) equals:",
    options: ["2xy + y³", "x² + 3xy²", "2xy + 3xy²", "x² + y³"],
    correct: 0,
    co: "CO2",
    bloom_level: "Apply",
  },
  {
    id: "q4",
    question: "Evaluate ∫∫_R xy dA where R = [0,1] × [0,2]:",
    options: ["1", "2", "1/2", "1/4"],
    correct: 0,
    co: "CO3",
    bloom_level: "Apply",
  },
  {
    id: "q5",
    question: "A function f(z) is analytic if it satisfies:",
    options: ["Laplace equation", "Cauchy-Riemann equations", "Poisson equation", "Heat equation"],
    correct: 1,
    co: "CO4",
    bloom_level: "Remember",
  },
];

export const sampleRoadmap = `## Semester Roadmap — Engineering Mathematics III

### 🎯 Focus Areas

#### Week 1-2: Strengthen Integration (CO3)
- Revisit double integral evaluation techniques
- Practice change of order of integration
- Solve 10 problems from past CAT papers

#### Week 3-4: Complex Analysis (CO4)
- Review Cauchy-Riemann equations
- Practice finding analytic functions
- Work through residue theorem applications

#### Week 5-6: Probability & Distributions (CO5)
- Study discrete and continuous distributions
- Practice moment generating functions
- Solve application-based problems

### 📹 Recommended Resources
- [3Blue1Brown - Essence of Calculus](https://youtube.com)
- [MIT OCW - Complex Analysis](https://youtube.com)
- [Khan Academy - Probability](https://youtube.com)

### 📊 Milestones
| Week | Target | Expected Score |
|------|--------|---------------|
| 2 | Complete CO3 revision | 15/20 |
| 4 | Complete CO4 revision | 14/20 |
| 6 | Complete CO5 revision | 16/20 |
`;

export const classRiskAnalytics = {
  subject_id: "sub_001",
  cycle: "CAT1",
  total_students: 7,
  risk_distribution: {
    "low-risk": 4,
    "moderate-risk": 1,
    "high-risk": 2,
  },
  weak_co_ranking: [
    { co: "CO4", count: 3, label: "Complex Analysis" },
    { co: "CO3", count: 2, label: "Integral Calculus" },
    { co: "CO5", count: 1, label: "Probability" },
  ],
  avg_precat: 56,
  avg_cat: 70.3,
  popular_recommendations: [
    { title: "Integration Techniques", count: 3 },
    { title: "Complex Analysis Fundamentals", count: 2 },
    { title: "Probability Review", count: 1 },
  ],
  popular_videos: [
    { title: "Double Integrals - Complete Guide", channel: "3Blue1Brown", views: 5 },
    { title: "Complex Analysis Full Course", channel: "MIT OpenCourseWare", views: 3 },
    { title: "Calculus III - Multiple Integrals", channel: "Professor Leonard", views: 2 },
  ],
};
