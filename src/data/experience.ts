import { PROFILE } from "@consts";
// Sources: original pre-update résumé and former src/content/experience/*.md entries.
// public/resume.pdf is now generated from these records; see IMPLEMENTATION_REPORT.md.

export type Role = {
    organization: string;
    role: string;
    period: string;
    duration?: string;
    location?: string;
    logo?: string;
    summary: string;
    highlights?: string[];
    skills?: string[];
};

// Industry roles held before the Ph.D. (Nov 2016 – Jul 2021). Highlights follow the user's LinkedIn entries.
export const industryExperience: Role[] = [
    {
        organization: "Cefalo",
        role: "Software Engineer",
        period: "Sep 2019 – Jul 2021",
        duration: "1 yr 11 mos",
        location: "Dhaka, Bangladesh",
        logo: "/image/company-logos/cefalo.png",
        summary:
            "Worked on an internal data-collection framework, client web projects, and the cloud infrastructure behind them.",
        highlights: [
            "Built Python web scrapers and data pipelines that automated data collection and processing from 250+ sources, cutting manual effort by about 60%.",
            "Developed and optimized WordPress e-commerce platforms with custom themes and plugins, serving 5,000+ monthly users and improving load times by 35%.",
            "Managed AWS cloud infrastructure for production systems, maintaining scalability, security, and 99.9% uptime.",
            "Enhanced Cefalo's internal recruitment platform with Laravel and Vue.js, streamlining workflows for 200+ active users.",
            "Worked with clients to gather requirements, propose technical solutions, and align implementations with business goals.",
        ],
        skills: ["Python", "Laravel", "Vue.js", "WordPress", "AWS"],
    },
    {
        organization: "Rapid Web Services",
        role: "Full-Stack Software Engineer",
        period: "May 2018 – Sep 2019",
        duration: "1 yr 5 mos",
        location: "Dhaka, Bangladesh",
        logo: "/image/company-logos/rapid-web-services.png",
        summary:
            "Developed and maintained the SeeBiz inventory management platform, used by multiple businesses.",
        highlights: [
            "Developed and maintained a scalable inventory management system with Laravel, Node.js, and React, handling 10,000+ daily requests with a 99% success rate.",
            "Built REST APIs and features for invoicing, multi-warehouse tracking, shrinkage detection, reorder alerts, and automated dropshipping.",
            "Worked in Agile teams to design and deliver end-to-end features across 3 major production releases.",
            "Improved performance and reliability through refactoring, query optimization, and CI/CD pipeline improvements.",
        ],
        skills: ["Laravel", "Node.js", "React", "REST APIs", "CI/CD"],
    },
    {
        organization: "Codalo",
        role: "Software Engineer",
        period: "Nov 2016 – Apr 2018",
        duration: "1 yr 6 mos",
        location: "Dhaka, Bangladesh",
        logo: "/image/company-logos/codalo.png",
        summary:
            "Built product prototypes, including a school management system later used by 20+ schools in Bangladesh.",
        highlights: [
            "Contributed to the design and development of a school management system deployed across 20+ schools nationwide.",
            "Built features for student and teacher administration, fees, courses, attendance, grading, and parent notifications.",
            "Tested releases, fixed bugs, and made iterative improvements based on client feedback to keep production stable.",
        ],
        skills: ["PHP", "JavaScript"],
    },
];

export type Course = {
    code: string; name: string;
    role: string;
    // One line for the CV.
    detail: string;
    summary: string; highlights: string[];
};

export type Teaching = {
    role: string;
    organization: string;
    period: string;
    // One-line summary of current teaching for the homepage.
    current: string;
    courses: Course[];
};

// Course details come from the course syllabi and the user's own account of each course.
export const teaching: Teaching = {
    role: "Graduate Teaching Assistant",
    organization: "Wayne State University",
    period: "Aug 2021 – Present",
    current: "Teaching BE 1600 Python Programming (Fall 2026)",
    courses: [
        {
            code: "BE 1600", name: "Introduction to Programming and Computation: Python",
            role: "Instructor",
            detail: "Instructor for lecture and labs; designed the course",
            summary: "An introductory programming course for students from across the university, many of whom are writing code for the first time. I teach the lecture and labs, and I designed the course, including its assignments, labs, project, and exams. The goal is for every student to finish the semester able to say, “I can write a program to do that.”",
            highlights: [
                "Problem solving comes first: decisions, loops, functions, and core data structures are each introduced through practical problems from math, science, and business.",
                "Hands-on labs where students design, write, and test their own solutions with help on hand.",
                "Libraries such as turtle, matplotlib, and pandas show students how programming applies to graphics and data.",
            ],
        },
        {
            code: "CSC 3020", name: "Java Programming",
            role: "Instructor",
            detail: "Instructor; designed assignments, labs, exams, and the final project",
            summary: "A programming course for computer science majors that moves from Java fundamentals to object-oriented design. I taught the lectures and designed the assignments, labs, exams, and final projects. I write code live in the IDE during lectures so students see how a program is built, run, and debugged.",
            highlights: [
                "Object-oriented programming in depth: classes, inheritance and polymorphism, interfaces, exception handling, file I/O, and GUIs with JavaFX.",
                "An individual final project where each student proposes an idea, revises it after feedback, and builds a working application.",
                "Practical skills with the JDK, the command line, and an IDE for writing, compiling, and debugging Java programs.",
            ],
        },
        {
            code: "CSC 1100", name: "Problem Solving and Programming (C++)",
            role: "Instructor",
            detail: "Instructor for lecture and lab; created all course materials",
            summary: "The first programming course in the computer science major, taught in C++. I taught both the lecture and the lab, and created the course materials, assignments, and exams. The course focuses on turning a problem into an algorithm, and the algorithm into a working, tested program.",
            highlights: [
                "C++ from the basics through functions, arrays, pointers and dynamic memory, and an introduction to classes and polymorphism.",
                "Regular labs so students practice each new idea in code soon after it is introduced.",
                "Hands-on coding exams run like a lab session, testing whether students can actually solve problems in code.",
            ],
        },
        {
            code: "CSC 3100", name: "Computer Architecture and Organization",
            role: "Lab instructor",
            detail: "Lab instructor; circuit design in Logicly and assembly programming",
            summary: "The lab section of the computer architecture course, where students turn ideas from lecture into working circuits and programs. I run the lab, explain each design task, and give feedback on students' designs. My work in this course was cited in my 2026 Outstanding Graduate Teaching Assistant Award.",
            highlights: [
                "Students design and test digital circuits in Logicly, a visual logic simulator, building up from logic gates to the ALU, memory, and CPU.",
                "Assembly programming on a simple simulator connects machine instructions to the hardware students built.",
            ],
        },
        {
            code: "CSC 4110", name: "Software Engineering",
            role: "Lab instructor",
            detail: "Lab teaching assistant; coached student teams through Scrum projects",
            summary: "The lab section of the software engineering course, where students experience how real software teams work. Students proposed projects that solve real-life problems and built them in teams over the semester using Scrum. I ran sprint meetings with each team, guided their planning and technical decisions, and gave feedback at every review.",
            highlights: [
                "Coached teams sprint by sprint, helping them set goals, solve problems, and deliver working features.",
                "Reviewed project documents and live product demos, and used peer reviews to help every team member contribute.",
                "Watched students learn to collaborate, divide work, and present their own contributions: the habits they need in industry.",
            ],
        },
        {
            code: "CSC 7301", name: "Bioinformatics I: Programming Lab (R)",
            role: "Lab instructor",
            detail: "Lab instructor; R programming for data analysis",
            summary: "The programming lab for a graduate bioinformatics course, which I taught in my first year as a Ph.D. student. Students learned R by solving data analysis problems, from basic data structures to statistical models and graphics.",
            highlights: [
                "R from the basics: vectors, matrices, lists, data frames, and reading data from files.",
                "Functions, probability distributions, statistical models, plotting, and R packages, applied in report-based projects.",
            ],
        },
    ],
};

export type Degree = {
    degree: string;
    field: string;
    institution: string;
    period: string;
};

export const education: Degree[] = [
    {
        degree: "Ph.D. Candidate",
        field: "Computer Science",
        institution: "Wayne State University",
        period: `2021 – Present · Expected ${PROFILE.EXPECTED_GRADUATION}`,
    },
    {
        degree: "M.Sc.",
        field: "Information Technology",
        institution: "Jahangirnagar University",
        period: "2017",
    },
    {
        degree: "B.Sc.",
        field: "Information Technology",
        institution: "Jahangirnagar University",
        period: "2015",
    },
];

// Award details supplied by the user from the April 16, 2026 notification letter.
export const teachingAward = {
    title: "Outstanding Graduate Teaching Assistant Award",
    issuer: "Department of Computer Science, Wayne State University",
    date: "April 16, 2026",
    year: "2026",
    description: "Recognized for dedication to student learning and engagement, innovative teaching support, and exceptional support for CSC 3100 in recent semesters.",
};
