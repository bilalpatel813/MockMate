import type { InterviewReport } from "../types/report";

const REPORTS_KEY = "mockmate_reports_v1";

export const reportService = {
  getAllReports(): InterviewReport[] {
    try {
      const raw = localStorage.getItem(REPORTS_KEY);
      return raw ? (JSON.parse(raw) as InterviewReport[]) : [];
    } catch {
      return [];
    }
  },

  saveReport(report: InterviewReport): void {
    const existing = this.getAllReports().filter((r) => r.sessionId !== report.sessionId);
    const updated = [report, ...existing].slice(0, 20);
    localStorage.setItem(REPORTS_KEY, JSON.stringify(updated));
  },

  getReportById(sessionId: string): InterviewReport | undefined {
    return this.getAllReports().find((r) => r.sessionId === sessionId);
  },
};