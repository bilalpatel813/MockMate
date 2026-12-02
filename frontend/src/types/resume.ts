export interface ResumeSkillGap {skill:string;status:string;explanation?:string;recommendation?:string}
export interface ResumeProjectEvaluation {name:string;assessment:string;strengths?:string[];improvements?:string[]}
export interface ResumeRoadmapItem {priority?:string;title:string;reason?:string;action?:string;timeframe?:string}
export interface ResumeAnalysisResult {
 id:string;summary:string;skills:string[];education:string[];experience:string[];projects:string[];strengths:string[];missing_skills:string[];suggested_topics:string[];
 analysis_status:"pending"|"processing"|"completed"|"failed";error_code:string;
 target_role?:string;overall_score?:number;score_breakdown?:Record<string,number>;weaknesses?:string[];
 skill_gaps?:ResumeSkillGap[];project_evaluations?:ResumeProjectEvaluation[];ats_feedback?:string[];recommendations?:string[];learning_roadmap?:ResumeRoadmapItem[];
}
export interface Resume {id:string;processing_status:"pending"|"processing"|"completed"|"failed";uploaded_at:string;analysis:ResumeAnalysisResult|null}
