import {
  BookOpen,
  Code2,
  Database,
  FileText,
  FolderKanban,
  GraduationCap,
  LayoutDashboard,
  ListChecks,
  MessageSquareText,
  Save,
  Settings,
  Terminal,
  TrendingUp,
} from "lucide-react";

export interface NavItem {
  label: string;
  href: string;
  icon: typeof LayoutDashboard;
  description: string;
}

export const NAV_ITEMS: NavItem[] = [
  {
    label: "Dashboard",
    href: "/",
    icon: LayoutDashboard,
    description: "Overview of your SQL learning activity.",
  },
  {
    label: "Syllabus",
    href: "/syllabus",
    icon: BookOpen,
    description: "Browse levels and chapters from Foundations to Professional.",
  },
  {
    label: "Lessons",
    href: "/lessons",
    icon: GraduationCap,
    description: "Structured 15-part lessons rendered from verified Git content.",
  },
  {
    label: "Playground",
    href: "/playground",
    icon: Terminal,
    description: "Run MySQL 8.4 queries inside an isolated practice sandbox.",
  },
  {
    label: "Practice",
    href: "/practice",
    icon: Code2,
    description: "Targeted SQL exercises graded against visible and hidden datasets.",
  },
  {
    label: "Assessments",
    href: "/assessments",
    icon: ListChecks,
    description: "Timed chapter quizzes, mock tests, and SQL challenges.",
  },
  {
    label: "Projects",
    href: "/projects",
    icon: FolderKanban,
    description: "Guided multi-step database projects with automated checks.",
  },
  {
    label: "Datasets",
    href: "/datasets",
    icon: Database,
    description: "Explore and reset the practice schemas used across lessons.",
  },
  {
    label: "Cheat Sheets",
    href: "/cheat-sheets",
    icon: FileText,
    description: "Quick reference sheets for syntax, joins, functions, and indexing.",
  },
  {
    label: "Interview Topics",
    href: "/interview-topics",
    icon: MessageSquareText,
    description: "Common SQL interview questions with model explanations.",
  },
  {
    label: "Saved Queries",
    href: "/saved-queries",
    icon: Save,
    description: "Manage your saved scripts and query history.",
  },
  {
    label: "Progress",
    href: "/progress",
    icon: TrendingUp,
    description: "Track accuracy, streaks, weak topics, and earned badges.",
  },
  {
    label: "Settings",
    href: "/settings",
    icon: Settings,
    description: "Profile, timezone, theme, and account preferences.",
  },
];
