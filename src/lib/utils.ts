import { clsx, type ClassValue } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatDate(date: Date) {
  return Intl.DateTimeFormat("en-US", {
    month: "short",
    day: "2-digit",
    year: "numeric",
    // Content dates like 2026-12-04 are parsed as UTC midnight; format them in UTC
    // so they don't show the day before in US time zones.
    timeZone: "UTC",
  }).format(date)
}
