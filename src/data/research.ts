import type { ResourceLink } from "@types";
import { PROFILE } from "@consts";

export const RESEARCH_VISION = [
    "I research Blockchain security, with a focus on smart contract vulnerability detection, account abstraction, stealth addresses, and zero-knowledge-based protocols. My work combines program analysis, machine learning, and adversarial evaluation to identify vulnerabilities at the source code, bytecode, and protocol levels.",
    "So far that has meant screening delegated account code before a user signs (AuthGuard-7702), paying gas for stealth addresses without linking them to their owners (PrivGas), finding bugs in on-chain proof verifiers (ZKScan), finding binding flaws between zero-knowledge proofs and the smart contracts that accept them (BindCheck, under review), and detecting misbehaving vehicles in V2X networks (Secure-BSM).",
];

export const researchDirections = [
    { title: "Robust account authorization", question: "How can wallets evaluate delegated code when attackers adapt to the screening method?", description: "Building on AuthGuard-7702, I aim to investigate richer behavior-preserving attacks and how bytecode screening can complement transaction simulation at the authorization boundary." },
    { title: "Privacy with abuse resistance", question: "How can transaction infrastructure preserve privacy while controlling sponsorship costs and abuse?", description: "Building on PrivGas, I aim to study how anonymity-set growth, timing leakage, and admission policies interact under realistic transaction workloads." },
    { title: "Proofs bound to intended actions", question: "How can an application ensure a valid proof authorizes the intended action and state transition?", description: "BindCheck, now under review, looks for binding flaws between zero-knowledge proofs and the smart contracts that accept them. This is a separate direction from ZKScan's analysis of verifier contracts." },
];

// A figure file is a name in src/assets/figures.
export type FigureSpec = { file: string; caption: string; alt: string };
export type ResearchStatus = { label: string; kind: "published" | "accepted" | "submitted" | "study" | "ongoing" };
export type ResearchProject = {
    slug: string; title: string; subtitle: string; summary: string;
    problem: string; contribution: string; approach: string; legacyAnchor?: string;
    status?: ResearchStatus; tags: string[]; publication?: string; links?: ResourceLink[];
    // Extra paper figures for the detail page, shown under the named section. The paper's key figure appears under Approach.
    figures?: (FigureSpec & { section: "problem" | "approach"; note?: string })[];
};

export const researchProjects: ResearchProject[] = [
    {
        slug: "authguard-7702", legacyAnchor: "eip-7702", title: "AuthGuard-7702",
        subtitle: "Screening delegate bytecode before account authorization",
        summary: "Checks the code behind an EIP-7702 account delegation before the user signs, using only the compiled bytecode. It is tested against an attacker who keeps rewriting that code to avoid detection.",
        problem: "With EIP-7702, an ordinary Ethereum account can hand control to a smart contract, called a delegate. Once the user signs, that contract acts with the account's full authority. At signing time the delegate is often new: it may have no reputation, no transaction history, and no published source code to inspect. An attacker who knows a screening service is in place can also keep changing the bytecode until it passes.",
        contribution: "AuthGuard-7702 screens a delegate using only its bytecode, so it works even for new contracts with no history or published source code. The paper also shows how to compare screeners fairly: against an adaptive attacker whose code changes are checked to keep the original behavior. Under that test, AuthGuard-Seq holds up much better than a simple logistic-regression screener, even though the two are not statistically different on ordinary test data.",
        approach: "AuthGuard-Seq reads the delegate's bytecode as a sequence of opcodes, the low-level instructions the Ethereum Virtual Machine (EVM) runs. It splits the sequence into chunks, encodes each chunk, and learns which chunks matter most for the decision. Contracts from the same family never appear in both training and test data, so the model cannot score well by memorizing near-copies. To test robustness, a simulated attacker combines bytecode transformations, and every transformed program is run in a real EVM to check that it still behaves like the original.",
        figures: [
            { section: "problem", file: "authguard-7702-screening-window.png", caption: "Fig. 1. EIP-7702 pre-authorization screening window.",
              note: "AuthGuard-7702 runs after the wallet fetches the delegate's code and before the user signs: the last point where an unsafe delegate can still be stopped.",
              alt: "Flow diagram in three stages. Authorization request: a dApp requests EIP-7702 authorization, and the wallet resolves the delegate address and retrieves its runtime bytecode, for which history, reputation, or verified source may be unavailable. Pre-authorization decision: AuthGuard-7702 screens the bytecode before signature and a risk score or warning is shown to the user, who decides. After authorization: the user either rejects or investigates, or authorizes the delegate, which then executes with the account's authority." },
            { section: "approach", file: "authguard-7702-attention-dilution.png", caption: "Fig. 3. Aggregation mass assigned to appended donor chunks under flooding.",
              note: "In a flooding attack, the attacker appends extra code to bury the harmful part. When the added code is twice the original size (200%), it makes up 63.1% of the chunks but receives only 37.6% of AuthGuard-Seq's attention, so the padding dilutes the decision far less than equal weighting would.",
              alt: "Line chart. As appended donor bytes grow from 0 to 200 percent of the original, the share of weight on appended chunks rises to about 0.63 under uniform chunk weighting but only to about 0.38 under learned chunk attention; the shaded gap, labelled dilution resisted, reaches 0.26." },
        ],
        tags: ["EIP-7702", "Bytecode Analysis", "Adversarial Evaluation"], publication: "authguard-7702",
    },
    {
        slug: "privgas", title: "PrivGas", subtitle: "Privacy-preserving gas sponsorship for stealth addresses",
        summary: "Pays gas for a stealth address without a top-up from a wallet that would identify its owner. The address spends a prepaid credit with a zero-knowledge proof, so the sponsor does not learn which credit is being used.",
        problem: "A stealth address (ERC-5564) is a fresh, one-time address that lets someone receive funds privately. But a fresh address holds no ETH, so it cannot pay the gas needed to move those funds. If the owner tops it up from a wallet they already use, that transfer links the stealth address back to them. A service that pays the gas instead must also stop people from collecting sponsored credits over and over (credit farming).",
        contribution: "PrivGas pays a stealth address's gas without a top-up from a wallet that would identify its owner, and without revealing which deposited credit is being spent. It also sets the admission fee high enough that farming sponsored credits does not pay off.",
        approach: "PrivGas splits sponsorship into three stages. Fund: the sender pays a non-refundable fee along with the transfer, which makes farming credits unprofitable. Bootstrap: a paymaster, a contract that pays gas on a user's behalf under ERC-4337, sponsors one deposit of a hidden credit (a commitment) into a shared Shielded Credit Pool. Spend: the stealth address proves with a Groth16 zero-knowledge proof that it owns one of the credits in the pool, without revealing which one. A nullifier, a one-time tag tied to that credit, stops the same credit from being spent twice.",
        tags: ["ERC-5564", "ERC-4337", "Privacy", "Groth16"], publication: "privgas-stealth-address-gas-sponsorship",
    },
    {
        slug: "zkscan", title: "ZKScan", subtitle: "Static analysis for on-chain zero-knowledge verifiers",
        summary: "A static analyzer for bugs specific to zero-knowledge proof verifier contracts written in Solidity and Yul, such as mistakes in pairing checks, Fiat-Shamir transcripts, and unchecked precompile results.",
        problem: "Many Ethereum applications, such as ZK rollups, accept a zero-knowledge proof only if an on-chain verifier contract says it is valid. If the verifier has a bug, a forged proof can be accepted. These bugs fall into a gap: circuit analyzers check the circuit, and general smart-contract tools look for common contract bugs, but neither focuses on the verifier's own logic.",
        contribution: "ZKScan is an analyzer built specifically for verifier contracts. The paper groups verifier-specific bugs into five vulnerability classes, builds a static analyzer that checks for them, and evaluates it on synthetic, audit-derived, and mainnet contracts.",
        approach: "ZKScan has ten detection rules grouped into five vulnerability classes, covering Groth16, PLONK, and FFLONK verifiers. It parses Solidity and inline Yul (Ethereum's low-level assembly language) into an intermediate representation and runs several detectors over it. One detector follows the result of each precompile call (a built-in Ethereum function used for elliptic-curve math) through the function, so a result that is checked a few lines later is not wrongly reported as unchecked.",
        figures: [
            { section: "problem", file: "zkscan-vulnerability-layers.png", caption: "Fig. 1. ZK vulnerability layers and audit tool coverage.",
              note: "Existing tools cover circuit constraints, compilers and libraries, and general application logic. ZKScan targets the verifier logic layer, which sits on-chain alongside the application.",
              alt: "Diagram pairing four vulnerability layers with audit tools: circuit constraints with Picus, Ecne, and Circomspect; compiler and library with MTZK and SNARKProbe; verifier logic with ZKScan (this work), highlighted; application logic with Slither and Mythril. Verifier logic and application logic are grouped as on-chain smart contract." },
        ],
        tags: ["ZK Verifiers", "Static Analysis", "Solidity", "Yul"], publication: "zkscan",
    },
    {
        slug: "secure-bsm", title: "Secure-BSM", subtitle: "Collaborative misbehavior detection in vehicular networks",
        summary: "Catches vehicles that send false or flooding safety messages. Each vehicle checks messages itself, nearby vehicles confirm reports together, and a Blockchain keeps trust records and enforces rate limits.",
        problem: "Connected vehicles broadcast Basic Safety Messages (BSMs) with their position, speed, and heading so that nearby vehicles can coordinate. An attacker can send false data, replay old messages, impersonate other vehicles (spoofing), or flood the channel. A detector must also avoid wrongly accusing honest vehicles whose readings are simply noisy.",
        contribution: "Safety decisions stay fast and local on each vehicle. The Blockchain handles the slower work of confirming reports, tracking trust, and revoking vehicles, and rate limits stop a single vehicle from flooding the network.",
        approach: "Each vehicle first checks incoming messages itself, for example whether a reported position and speed are physically possible. Nearby vehicles then confirm or reject a report together on a local ledger, the Pocket Ledger. A global Root Ledger keeps longer-term records and can revoke a vehicle. Verifiable Rate-limit Tokens cap how many messages each vehicle can send. Immediate safety decisions are made on the vehicle and never wait for Blockchain consensus.",
        figures: [
            { section: "problem", file: "secure-bsm-threat-model.png", caption: "Fig. 2. High-level DoS attack scenario and threat model.",
              note: "An attacker floods the channel with high-rate safety messages and overwhelms a nearby vehicle. Honest vehicles check rate-limit tokens through the Pocket Ledger, and once the attacker's quota runs out, its messages are blocked.",
              alt: "Illustration of a highway: a red attacker car sends a flood of high-rate safety messages that creates a jamming zone around a blue victim car, saturating the channel. Green legitimate vehicles exchange honest messages and run Pocket Ledger consensus and rate-limit token checks, coordinated by a Root Ledger acting as token manager; the attacker's quota is exhausted and it is blocked." },
        ],
        tags: ["V2X", "Collaborative Detection", "Blockchain"], publication: "secure-bsm-blockchain-misbehavior-detection",
    },
    {
        slug: "bindcheck", legacyAnchor: "zk-security", title: "BindCheck", subtitle: "Finding binding flaws between zero-knowledge proofs and smart contracts",
        summary: "Finds binding flaws: cases where a smart contract accepts a valid zero-knowledge proof but does not check that the proof is about the right action, state, or context.",
        problem: "A zero-knowledge proof can be mathematically valid and still be misused. If a contract does not tie the proof to what it is meant to approve, a valid proof can end up authorizing the wrong action, in the wrong context, or for the wrong state change.",
        contribution: "BindCheck treats binding flaws as their own class of vulnerability and provides a way to find them automatically in smart contracts that accept zero-knowledge proofs. Results are not public yet because the paper is under review.",
        approach: "BindCheck examines how smart contracts use the proofs they accept and flags places where a proof is not tied to the intended action. This is separate from ZKScan, which checks the verifier code itself. The paper is under review, so results are not public yet.",
        tags: ["Zero-Knowledge Proofs", "Smart Contracts", "Binding Flaws"], publication: "bindcheck",
    },
    // Earlier publications: same detail-page structure, no home-page card.
    {
        slug: "scientific-workflow-engine", title: "Scientific Workflow Engine", subtitle: "Starting workflow tasks as soon as their input data is ready",
        summary: "A workflow engine design for the DATAVIEW system that starts each task as soon as the data it needs is ready, instead of waiting for every earlier task to finish.",
        problem: "A scientific workflow chains many tasks together, and later tasks use the outputs of earlier ones. In current workflow systems running in the cloud, running a task and moving its data are separate steps. As a result, a task can start only after all of its predecessor tasks have completely finished, even when the specific data it needs is already available. That waiting adds unnecessary delay to the whole workflow.",
        contribution: "A new rule for deciding when a task can start, called the data dependency model: a task is released when its input data is ready, not when its predecessor tasks finish. The paper also contributes a new workflow executor and task executors that put this rule into practice in DATAVIEW, and two use case studies showing that the design can significantly reduce a workflow's overall execution time.",
        approach: "Each link in the workflow records which specific output one task passes to the next. A workflow planner first decides which virtual machine (VM) will run each task. The workflow executor on the master node then dispatches tasks in parallel to task executors on worker VMs, releasing each task the moment its incoming data is ready. The executor also tracks each task's progress and scales the number of VMs up or down with the workload.",
        figures: [
            { section: "problem", file: "scientific-workflow-engine-dependency-models.png", caption: "Fig. 1 and Fig. 2. Task dependency model (left) and data dependency model (right).",
              note: "On the left, tasks B and C both wait until task A has finished completely. On the right, each link names the output it carries, so B can start as soon as out1 is ready and C as soon as out2 is ready.",
              alt: "Two workflow diagrams side by side. In both, task A produces two outputs, out1 and out2; task B uses out1 and task C uses out2. In the left diagram the links are labelled only (A, B) and (A, C). In the right diagram the links are labelled (A, out1, B) and (A, out2, C), naming the data each link carries." },
        ],
        tags: ["Scientific Workflows", "Cloud Computing", "Task Scheduling"], publication: "scientific-workflow-engine",
    },
    {
        slug: "smart-fire-detection-system", title: "Smart Fire Detection", subtitle: "An Arduino-based system that detects smoke and sends emergency alerts",
        summary: "An Arduino-based embedded system that detects smoke, sounds an alarm, and sends warning messages to an emergency contact and the nearest help center.",
        problem: "House fires cost lives and cause major property losses, and help can take time to arrive. Many home fires happen where smoke alarms are missing, not working, or neglected. A single standalone sensor also cannot warn anyone outside the building, such as the owner or the fire department.",
        contribution: "A complete fire-warning system that combines smoke detection, a local alarm, and remote notification in one device. In the authors' tests, it detected smoke, switched on the alarm, and sent warning messages to the designated phone numbers. The paper proposes the design for homes, workplaces, ships, and industrial sites.",
        approach: "The system has three modules built around an Arduino Uno. The Smoke Detection Module uses an MQ-2 gas sensor to watch for high levels of smoke in the air. When smoke is detected, the Notification Send Module uses a SIM800L GSM module to send a warning message to an emergency contact and to the nearest help center, such as the fire department. At the same time, the Emergency Alarm Module sounds a buzzer and turns on a warning light so that people nearby know to get out.",
        tags: ["Embedded Systems", "IoT", "Arduino"], publication: "smart-fire-detection-system",
    },
    {
        slug: "covid-vaccine-sentiment-analysis", title: "COVID-19 Vaccine Sentiment", subtitle: "Measuring public opinion about vaccines from Twitter posts",
        summary: "Collects tweets about the Pfizer, Moderna, and AstraZeneca COVID-19 vaccines and classifies each one as positive, negative, or neutral using NLP and a KNN classifier.",
        problem: "During the COVID-19 pandemic, many people shared their views about vaccine safety and effectiveness on Twitter. These opinions can help health authorities understand public trust, but there are far too many tweets to read by hand.",
        contribution: "A comparison of public sentiment toward three vaccines, drawn from tweets. Pfizer (47.29% positive) and Moderna (46.16% positive) received more positive sentiment than AstraZeneca (40.08% positive). The paper suggests that authorities could use this kind of analysis to understand which vaccines people trust.",
        approach: "Tweets about each vaccine are collected through the Twitter API. The text is cleaned with natural language processing (NLP): removing special characters, splitting text into words (tokenization), normalizing it, and reducing words to their base form (lemmatization). Each tweet is then scored for polarity (how positive or negative it is) and subjectivity (how much it expresses opinion rather than fact). A supervised k-nearest neighbors (KNN) classifier uses these scores to label each tweet as positive, negative, or neutral.",
        tags: ["NLP", "Sentiment Analysis", "Machine Learning"], publication: "covid-vaccine-sentiment-analysis",
    },
    {
        slug: "liver-disease-prediction-lasso", title: "Liver Disease Prediction", subtitle: "Early diagnosis from patient lab data with machine learning and LASSO feature selection",
        summary: "Predicts liver disease from patient lab data by comparing eight machine-learning classifiers, with LASSO selecting the most useful measurements.",
        problem: "Liver disease kills many people worldwide, and treatment works best when it starts early. Diagnosis often relies on a specialist's visual reading of liver tissue, which studies put at around 72% accuracy. Routine lab data could support earlier diagnosis, but it is not clear which measurements matter most or which algorithm predicts best.",
        contribution: "A comparison of eight classifiers for predicting liver disease, with and without LASSO feature selection. Using only the features LASSO selected improved accuracy for every model. The decision tree performed best, with about 94.3% accuracy, 92% precision, and a 96% F1-score.",
        approach: "The patient dataset is cleaned, transformed, and standardized. LASSO (least absolute shrinkage and selection operator) then ranks the input features and keeps the most informative ones. Eight classifiers (logistic regression, decision tree, random forest, AdaBoost, KNN, linear discriminant analysis, gradient boosting, and SVM) are trained on both the full feature set and the selected features. They are compared using 10-fold cross-validation on accuracy, precision, sensitivity, and F1-score.",
        figures: [
            { section: "approach", file: "liver-disease-lasso-features.png", caption: "Fig. 4. Feature importance using the LASSO technique.",
              note: "The six features LASSO selected, from most to least important: albumin (ALB), alkaline phosphatase (Alkphos), SGPT, total bilirubin, age, and direct bilirubin.",
              alt: "Bar chart of features selected by LASSO, ranked by importance: ALB highest at about 0.010, then Alkphos and SGPT at about 0.007, total bilirubin at about 0.004, age at about 0.002, and direct bilirubin at about 0.001." },
        ],
        tags: ["Machine Learning", "Healthcare", "Feature Selection"], publication: "liver-disease-prediction-lasso",
    },
    {
        slug: "adaptive-noc-routing", title: "Adaptive NoC Routing", subtitle: "Bandwidth-aware routing and buffer allocation for on-chip mesh networks",
        summary: "A modified XY routing algorithm for 2D mesh networks-on-chip that chooses each hop based on available bandwidth and allocates router buffers on demand.",
        problem: "Modern chips connect processors, memory, and other components through a network-on-chip (NoC), where routers pass data packets between nodes arranged in a grid. The standard XY routing algorithm always sends packets along a fixed path, first along the X direction and then along Y, so it cannot steer around busy links. Router buffers also take up chip area, so they must stay small without causing dropped packets.",
        contribution: "A routing algorithm that adapts to traffic, combined with a priority-based buffer allocation scheme. In simulation, the paper reports better latency and throughput than traditional XY routing; the algorithm clearly outperformed Odd-Even routing and did slightly better than DyAD routing under medium load. The paper also studies how the number of virtual channels in each router affects latency and packet drops.",
        approach: "At each router, the algorithm gives every output direction (north, east, south, west) a weight based on its available bandwidth and how far the packet still has to travel in that direction. Directions without enough bandwidth get zero weight, and the packet is sent in the direction with the highest weight. The chosen route is saved in a lookup table, and buffer space (virtual channels) is assigned on demand according to what the route needs. The design was evaluated on a 4×4 mesh in the NIRGAM simulator.",
        figures: [
            { section: "problem", file: "adaptive-noc-routing-mesh.png", caption: "Fig. 1. System model of an on-chip network.",
              note: "Nine components, such as processors, memory, and audio and video units, sit in a 3×3 grid. Each one connects to a switch, and the switches pass packets between neighboring nodes.",
              alt: "A 3 by 3 mesh network-on-chip: nine IP cores (processor, video receiver, audio receiver, memory, digital signal processor, memory, video transmitter, audio I/O interface, audio transmitter) each attach through a network interface to a switch, and the switches are linked to their horizontal and vertical neighbors." },
        ],
        tags: ["Network-on-Chip", "Routing", "Computer Architecture"], publication: "adaptive-noc-routing",
    },
];

export const featuredResearchSlugs = ["bindcheck", "authguard-7702", "privgas", "zkscan", "secure-bsm"];
export const featuredResearch = featuredResearchSlugs.map(slug => researchProjects.find(p => p.slug === slug)!);

export type Publication = {
    slug: string; title: string; authors?: string[]; venue: string; shortVenue?: string;
    // "submitted": under review; year is the submission year and is not shown as a publication year.
    pages?: string; year: number; status: "published" | "accepted" | "submitted";
    // A presentation is independent of acceptance/publication; never inferred from status.
    presented?: boolean;
    group: "selected" | "earlier"; doi?: string; links?: ResourceLink[]; bibtex?: string;
    // Key figure shown beside the listing and under Approach on the detail page.
    figure?: FigureSpec;
};
const ME = PROFILE.PUBLICATION_NAME;
const collaborators = [ME, "Anik Tahabilder", "Changxin Bai", "Qiang Zhu", "Shiyong Lu"];
const scholarLink = (citationId: string): ResourceLink => ({ label: "Google Scholar", icon: "scholar", href: `https://scholar.google.com/citations?view_op=view_citation&hl=en&user=-K7OkFUAAAAJ&citation_for_view=-K7OkFUAAAAJ:${citationId}` });
export const doiUrl = (doi: string) => `https://doi.org/${doi}`;
export const publications: Publication[] = [
    { slug: "bindcheck", title: "BindCheck: Finding Binding Flaws Between Zero-Knowledge Proofs and Blockchain Smart Contracts", authors: collaborators,
      venue: "IEEE European Symposium on Security and Privacy (EuroS&P)", shortVenue: "IEEE EuroS&P", year: 2026, status: "submitted", group: "selected" },
    { slug: "authguard-7702", title: "Pre-Authorization Screening of EIP-7702 Account Delegation in Ethereum Blockchain under an Execution-Audited Adaptive Adversary", authors: collaborators,
      venue: "8th IEEE International Conference on Trust, Privacy and Security in Intelligent Systems, and Applications (TPS)", shortVenue: "IEEE TPS", year: 2026, status: "accepted", group: "selected",
      figure: { file: "authguard-7702.png", caption: "Fig. 2. AuthGuard-Seq architecture and validation-fitted post-processing.", alt: "Architecture diagram: runtime bytecode is disassembled and split into 256-token opcode chunks; a shared chunk encoder and learned chunk attention build a contract representation; a risk prediction head outputs a logit that is temperature-scaled and mapped to High, Warning, Caution, or No Warning tiers using validation-derived thresholds." },
      links: [{ label: "Paper (PDF)", href: "/papers/authguard-7702.pdf", icon: "file" }] },
    { slug: "privgas-stealth-address-gas-sponsorship", title: "PrivGas: A Privacy-Preserving Gas Sponsorship Protocol for Blockchain Stealth Addresses", authors: collaborators,
      venue: "2026 IEEE 4th International Conference on Artificial Intelligence, Blockchain, and Internet of Things (AIBThings)", shortVenue: "IEEE AIBThings", pages: "1–5", year: 2026, status: "published", presented: true, group: "selected", doi: "10.1109/AIBThings71029.2026.11771402",
      figure: { file: "privgas.png", caption: "Fig. 1. PrivGas architecture and three-stage protocol flow.", alt: "Three-stage protocol diagram: in Fund, a sender pays a non-refundable fee through an announcement registry; in Bootstrap, a paymaster deposits a credit into a shielded credit pool; in Spend, the stealth account redeems the credit with a zero-knowledge proof through the ERC-4337 EntryPoint and its nullifier is marked spent." },
      links: [{ label: "Paper (PDF)", href: "/papers/privgas.pdf", icon: "file" }, scholarLink("mVmsd5A6BfQC")] },
    { slug: "zkscan", title: "ZKScan: A Static Analyzer for Smart Contract Based Zero-Knowledge Proof Verifiers on Blockchains", authors: ["Anik Tahabilder", ME, "Changxin Bai", "Qiang Zhu", "Shiyong Lu"],
      venue: "2026 IEEE 4th International Conference on Artificial Intelligence, Blockchain, and Internet of Things (AIBThings)", shortVenue: "IEEE AIBThings", pages: "1–5", year: 2026, status: "published", group: "selected", doi: "10.1109/AIBThings71029.2026.11771375",
      figure: { file: "zkscan.png", caption: "Fig. 2. ZKScan multi-stage analysis pipeline and detector routing.", alt: "Pipeline diagram: Solidity and Yul source is parsed, constants are resolved, and a VerifierIR is built; IR-level, dataflow, and source-level detectors run in parallel and their results are deduplicated and filtered into findings." },
      links: [{ label: "Paper (PDF)", href: "/papers/zkscan.pdf", icon: "file" }, scholarLink("9ZlFYXVOiuMC")] },
    { slug: "secure-bsm-blockchain-misbehavior-detection", title: "Secure-BSM: Blockchain-Assisted Collaborative Misbehavior Detection in Vehicular Networks", authors: [ME, "Yi Zhu", "Shiyong Lu"],
      venue: "2026 IEEE 4th International Conference on Mobility, Operations, Services and Technologies (MOST)", shortVenue: "IEEE MOST", pages: "160–171", year: 2026, status: "published", group: "selected", doi: "10.1109/MOST69733.2026.00026",
      figure: { file: "secure-bsm.png", caption: "Fig. 1. Three-layer architecture of Secure-BSM.", alt: "Vehicles in two road zones form Pocket Ledgers that reach consensus on misbehavior reports, such as against an attacker vehicle, and synchronize with a global Root Ledger holding the vehicle registry, rate-limit token manager, and reputation vault." },
      links: [{ label: "Paper (PDF)", href: "/papers/secure-bsm.pdf", icon: "file" }, scholarLink("Wp0gIr-vW9MC")] },
    {
        slug: "scientific-workflow-engine",
        title: "A generic efficient scientific workflow engine for the optimizations of run-time execution",
        authors: ["Changxin Bai", "Junwen Liu", "Anik Tahabilder", ME, "Shiyong Lu", "Dunren Che"],
        venue: "2023 IEEE International Conference on Software Services Engineering (SSE)",
        pages: "98–103",
        shortVenue: "IEEE SSE",
        year: 2023,
        status: "published",
        group: "earlier",
        doi: "10.1109/SSE60056.2023.00023",
        bibtex: `@inproceedings{bai2023workflow,
  title = {A Generic Efficient Scientific Workflow Engine for the Optimizations of Run-Time Execution},
  author = {Bai, Changxin and Liu, Junwen and Tahabilder, Anik and Imran, M. M. and Lu, Shiyong and Che, Dunren},
  booktitle = {2023 IEEE International Conference on Software Services Engineering (SSE)},
  publisher = {IEEE},
  year = {2023},
  pages = {98--103},
  doi = {10.1109/SSE60056.2023.00023}
}`,
        figure: { file: "scientific-workflow-engine.png", caption: "Fig. 3. Workflow engine architecture in the cloud.", alt: "Three-layer architecture: workflow planners (T-Cluster, IC-PCP, LPOD) produce a schedule for workflow executors (Alpha, Beta, Gamma), which dispatch tasks through the cloud to task executors running on separate virtual machines." },
        links: [{ label: "Paper (PDF)", href: "/papers/scientific-workflow-engine.pdf", icon: "file" }, scholarLink("ufrVoPGSRksC")],
    },
    {
        slug: "smart-fire-detection-system",
        title: "An automated smart embedded system on fire detection and prevention for ensuring safety",
        authors: ["F. M. Javed Mehedi Shamrat", "Aliza Ahmed Khan", "Zakia Sultana", ME, "Md Abdulla", "Ankit Khater"],
        venue: "2021 2nd International Conference on Smart Electronics and Communication (ICOSEC)",
        pages: "978–983",
        shortVenue: "ICOSEC",
        year: 2021,
        status: "published",
        group: "earlier",
        doi: "10.1109/ICOSEC51865.2021.9591807",
        bibtex: `@inproceedings{shamrat2021fire,
  title = {An Automated Smart Embedded System on Fire Detection and Prevention for Ensuring Safety},
  author = {Shamrat, F. M. Javed Mehedi and Khan, Aliza Ahmed and Sultana, Zakia and Imran, M. M. and Abdulla, Md and Khater, Ankit},
  booktitle = {2021 2nd International Conference on Smart Electronics and Communication (ICOSEC)},
  publisher = {IEEE},
  year = {2021},
  pages = {978--983},
  doi = {10.1109/ICOSEC51865.2021.9591807}
}`,
        figure: { file: "smart-fire-detection.png", caption: "Fig. 6. The proposed smart embedded fire-safety system.", alt: "System diagram: an Arduino with an MQ-2 gas sensor, SIM800L GSM module, and buzzer is placed in a kitchen test environment and contacts a help center and an emergency contact when smoke is detected." },
        links: [{ label: "Paper (PDF)", href: "/papers/smart-fire-detection.pdf", icon: "file" }, scholarLink("2osOgNQ5qMEC")],
    },
    {
        slug: "covid-vaccine-sentiment-analysis",
        title: "Sentiment analysis on twitter tweets about COVID-19 vaccines using NLP and supervised KNN classification algorithm",
        authors: [
            "F. M. Javed Mehedi Shamrat",
            "Sovon Chakraborty",
            ME,
            "Jannatun Naeem Muna",
            "Md Masum Billah",
            "Protiva Das",
            "Md Obaidur Rahman",
        ],
        venue: "Indonesian Journal of Electrical Engineering and Computer Science, 23(1)",
        pages: "463–470",
        shortVenue: "IJEECS",
        year: 2021,
        status: "published",
        group: "earlier",
        doi: "10.11591/ijeecs.v23.i1.pp463-470",
        bibtex: `@article{shamrat2021sentiment,
  title = {Sentiment Analysis on Twitter Tweets about COVID-19 Vaccines Using NLP and Supervised KNN Classification Algorithm},
  author = {Shamrat, F. M. Javed Mehedi and Chakraborty, Sovon and Imran, M. M. and Muna, Jannatun Naeem and Billah, Md Masum and Das, Protiva and Rahman, Md Obaidur},
  journal = {Indonesian Journal of Electrical Engineering and Computer Science},
  volume = {23},
  number = {1},
  pages = {463--470},
  year = {2021},
  doi = {10.11591/ijeecs.v23.i1.pp463-470}
}`,
        figure: { file: "covid-vaccine-sentiment.png", caption: "Fig. 1. Proposed system diagram.", alt: "Pipeline diagram: tweets are collected, preprocessed with NLP (removing special characters, tokenization, normalization, lemmatization), scored for polarity and subjectivity, classified with a supervised KNN algorithm, and visualized." },
        links: [{ label: "Paper (PDF)", href: "/papers/covid-vaccine-sentiment.pdf", icon: "file" }, scholarLink("u-x6o8ySG0sC")],
    },
    {
        slug: "liver-disease-prediction-lasso",
        title: "Supervised machine learning based liver disease prediction approach with LASSO feature selection",
        authors: [
            "Saima Afrin",
            "F. M. Javed Mehedi Shamrat",
            "Tafsirul Islam Nibir",
            "Mst. Fahmida Muntasim",
            "Md. Shakil Moharram",
            ME,
            "Md Abdulla",
        ],
        venue: "Bulletin of Electrical Engineering and Informatics, 10(6)",
        pages: "3369–3376",
        shortVenue: "BEEI",
        year: 2021,
        status: "published",
        group: "earlier",
        doi: "10.11591/eei.v10i6.3242",
        bibtex: `@article{afrin2021liver,
  title = {Supervised Machine Learning Based Liver Disease Prediction Approach with LASSO Feature Selection},
  author = {Afrin, Saima and Shamrat, F. M. Javed Mehedi and Nibir, Tafsirul Islam and Muntasim, Mst. Fahmida and Moharram, Md. Shakil and Imran, M. M. and Abdulla, Md},
  journal = {Bulletin of Electrical Engineering and Informatics},
  volume = {10},
  number = {6},
  pages = {3369--3376},
  year = {2021},
  doi = {10.11591/eei.v10i6.3242}
}`,
        figure: { file: "liver-disease-lasso.png", caption: "Fig. 1. Proposed system diagram.", alt: "Pipeline diagram: the liver disease dataset is cleaned and transformed, standardized, and split into all features and LASSO-selected features; eight classifiers are trained with 10-fold cross-validation and compared by accuracy, precision, sensitivity, and F1-score." },
        links: [{ label: "Paper (PDF)", href: "/papers/liver-disease-lasso.pdf", icon: "file" }, scholarLink("9yKSN-GCB0IC")],
    },
    {
        slug: "adaptive-noc-routing",
        title: "An adaptive routing algorithm for on-chip 2D mesh network with an efficient buffer allocation scheme",
        authors: ["Syeda Tanjila Atik", ME, "Julkar N. Mahi", "Jenia A. Jeba", "Z. I. Chowdhury", "M. S. Kaiser"],
        venue: "2018 International Conference on Computer, Communication, Chemical, Material and Electronic Engineering (IC4ME2)",
        pages: "1–4",
        shortVenue: "IC4ME2",
        year: 2018,
        status: "published",
        group: "earlier",
        doi: "10.1109/IC4ME2.2018.8465582",
        bibtex: `@inproceedings{atik2018routing,
  title = {An Adaptive Routing Algorithm for On-Chip 2D Mesh Network with an Efficient Buffer Allocation Scheme},
  author = {Atik, Syeda Tanjila and Imran, M. M. and Mahi, Julkar N. and Jeba, Jenia A. and Chowdhury, Z. I. and Kaiser, M. S.},
  booktitle = {2018 International Conference on Computer, Communication, Chemical, Material and Electronic Engineering (IC4ME2)},
  publisher = {IEEE},
  year = {2018},
  pages = {1--4},
  doi = {10.1109/IC4ME2.2018.8465582}
}`,
        figure: { file: "adaptive-noc-routing.png", caption: "Fig. 2. Model of the router architecture.", alt: "Router diagram: five input channels (local, east, west, north, south) feed virtual-channel buffers; route decision, VC allocator, and switch allocation units control a crossbar that drives five output channels." },
        links: [{ label: "Paper (PDF)", href: "/papers/adaptive-noc-routing.pdf", icon: "file" }, scholarLink("u5HHmVD_uO8C")],
    },
];

export function publicationLinks(publication: Publication): ResourceLink[] {
    return [...(publication.links ?? []), ...(publication.doi ? [{ label: "DOI", href: doiUrl(publication.doi), icon: "file" as const }] : [])];
}
export function projectPublication(project: ResearchProject) { return publications.find(p => p.slug === project.publication); }
export function researchStatus(project: ResearchProject): ResearchStatus {
    const paper = projectPublication(project);
    if (!paper) return project.status ?? { label: "Ongoing research", kind: "ongoing" };
    if (paper.status === "submitted") return { kind: "submitted", label: `Under review · ${paper.shortVenue ?? paper.venue}` };
    return { kind: paper.status, label: `${paper.status === "accepted" ? "Accepted" : "Published"} · ${paper.shortVenue ?? paper.venue} ${paper.year}` };
}
export function researchLinks(project: ResearchProject): ResourceLink[] {
    const paper = projectPublication(project);
    return [...(paper ? publicationLinks(paper) : []), ...(project.links ?? [])].filter((link, i, links) => links.findIndex(other => other.href === link.href) === i);
}
export function publicationBibtex(paper: Publication): string {
    if (paper.bibtex) return paper.bibtex;
    const field = (name: string, value?: string) => value ? `  ${name} = {${value}},\n` : "";
    // Key in the usual style: first author's surname, year, first title word (e.g. imran2026privgas).
    const word = (text?: string) => (text ?? "").toLowerCase().replace(/[^a-z0-9]/g, "");
    const key = `${word(paper.authors?.[0]?.split(" ").at(-1))}${paper.year}${word(paper.title.split(/[\s:]/)[0])}`;
    return `@inproceedings{${key},\n${field("title", paper.title)}${field("author", paper.authors?.join(" and "))}${field("booktitle", paper.venue)}${field("year", String(paper.year))}${field("pages", paper.pages?.replace("–", "--"))}${field("doi", paper.doi)}${field("note", paper.status === "accepted" ? "Accepted" : undefined)}}`;
}
