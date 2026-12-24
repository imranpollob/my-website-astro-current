import type { Site, Page, Links, Socials } from "@types";

// Global
export const SITE: Site = {
  TITLE: "M M Imran (Pollob)",
  HOME_TITLE: "M M Imran (Pollob) — Blockchain Security Researcher",
  DESCRIPTION:
    "Blockchain security researcher and former software engineer. Ph.D. candidate at Wayne State University studying smart contracts and zero-knowledge proofs.",
  AUTHOR: "M M Imran (Pollob)",
};

// Identity shown in the hero, metadata, and structured data.
export const PROFILE = {
  NAME: "M M Imran (Pollob)",
  // Name used on publications and the CV.
  PUBLICATION_NAME: "M M Imran",
  ROLE: "Blockchain Security Researcher",
  FORMER_ROLE: "Former Software Engineer",
  HEADLINE: "Blockchain Security Researcher · Former Software Engineer",
  THEMES: ["Smart Contract Security", "Programmable Accounts", "Privacy", "Zero-Knowledge Systems"],
  AFFILIATION: "Wayne State University",
  LOCATION: "Detroit, MI",
  EMAIL: "mmimran@wayne.edu",
  PHOTO: "/image/imran-pollob.jpg",
  CV_URL: "/academic-cv.pdf",
  RESUME_URL: "/industry-research-resume.pdf",
  EXPECTED_GRADUATION: "2027",
  JOB_MARKET: "Seeking faculty and industry research positions in Blockchain security.",
};

// Research Page
export const RESEARCH: Page = {
  TITLE: "Research",
  SEO_TITLE: "Research: Blockchain Security, Privacy & ZK",
  DESCRIPTION:
    "Research on security and privacy in decentralized, programmable, and zero-knowledge systems, with AuthGuard-7702, PrivGas, ZKScan, and Secure-BSM.",
};

// Projects Page
export const PROJECTS: Page = {
  TITLE: "Projects",
  SEO_TITLE: "Projects: Open-Source Tools & Engineering",
  DESCRIPTION:
    "Smart contract protocols, security tools, and software engineering projects by Imran Pollob.",
};

// Shorts: tap-through animated explainers
export const SHORTS: Page = {
  TITLE: "Shorts",
  SEO_TITLE: "Shorts: Blockchain, Systems and Coding Explainers",
  DESCRIPTION:
    "Animated, narrated explainers in 16 playlists: blockchain and smart contracts, system design and distributed systems, Go and Rust, security, and the NeetCode 150 coding problems. A few minutes each.",
};

// Primary navigation. The name/logo links to Home; CV opens the PDF.
export const LINKS: Links = [
  { TEXT: "Home", HREF: "/" },
  {
    TEXT: "Research",
    HREF: "/research",
  },
  {
    TEXT: "Projects",
    HREF: "/projects",
  },
  { TEXT: "Teaching", HREF: "/teaching" },
  { TEXT: "Shorts", HREF: "/shorts" },
  {
    TEXT: "CV",
    HREF: PROFILE.CV_URL,
    EXTERNAL: true,
    ITEMS: [
      { TEXT: "Academic CV", HREF: PROFILE.CV_URL, DESCRIPTION: "For faculty & research positions" },
      { TEXT: "Industry Résumé", HREF: PROFILE.RESUME_URL, DESCRIPTION: "For industry research & engineering roles" },
    ],
  },
];

// Socials
export const SOCIALS: Socials = [
  {
    NAME: "Email",
    ICON: "email",
    TEXT: PROFILE.EMAIL,
    HREF: `mailto:${PROFILE.EMAIL}`,
  },
  {
    NAME: "Google Scholar",
    ICON: "google-scholar",
    TEXT: "Google Scholar",
    HREF: "https://scholar.google.com/citations?user=-K7OkFUAAAAJ&hl=en",
  },
  {
    NAME: "GitHub",
    ICON: "github",
    TEXT: "GitHub",
    HREF: "https://github.com/imranpollob",
  },
  {
    NAME: "LinkedIn",
    ICON: "linkedin",
    TEXT: "LinkedIn",
    HREF: "https://www.linkedin.com/in/imranpollob/",
  },
];

export const SCHOLAR_URL = SOCIALS.find((social) => social.ICON === "google-scholar")!.HREF;
export const GITHUB_URL = SOCIALS.find((social) => social.ICON === "github")!.HREF;
