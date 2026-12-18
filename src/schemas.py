from enum import Enum
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)


class SubmittedFact(StrictModel):
    evidence_id: str = Field(min_length=1)
    original_text: str = Field(min_length=1)


class ChargeSheetInput(StrictModel):
    document_type: Literal['tribunal_charge_sheet']
    case_id: Literal['TRB-JS-001']
    charge_sheet: str = Field(min_length=1)
    facts: list[SubmittedFact] = Field(min_length=8, max_length=8)


Text = str


class ClaimKind(str, Enum):
    FACT = 'FACT'
    INFERENCE = 'INFERENCE'
    PREDICTION = 'PREDICTION'
    COUNTERFACTUAL = 'COUNTERFACTUAL'
    NORMATIVE = 'NORMATIVE'
    PROFILE_CONCESSION = 'PROFILE_CONCESSION'


class Claim(StrictModel):
    text: str = Field(min_length=1)
    kind: ClaimKind
    evidence_ids: list[str]


class Point(StrictModel):
    text: str = Field(min_length=1)
    evidence_ids: list[str] = Field(min_length=1)


class Alternative(StrictModel):
    name: str = Field(min_length=1)
    feasibility: str = Field(min_length=1)
    time_available: str = Field(min_length=1)
    control_of_forces: str = Field(min_length=1)
    failure_consequences: str = Field(min_length=1)
    evidence_ids: list[str] = Field(min_length=1)


class SubmissionAudit(StrictModel):
    claims: list[Claim] = Field(min_length=1)
    alternatives: list[Alternative]
    requirements_addressed: list[str]
    admissions_addressed: list[str]
    question_answers: dict[str, str]
    argument_references: list[str]
    principle_references: list[str]


class Advocate(StrictModel):
    role_id: Literal['jon_snow', 'tyrion', 'daenerys', 'grey_worm']
    position: str = Field(min_length=1)
    arguments: list[Point] = Field(min_length=3, max_length=3)
    strongest_opposition: str = Field(min_length=1)
    response: str = Field(min_length=1)
    doubt: str = Field(min_length=1)
    closing: str = Field(min_length=1)
    audit: SubmissionAudit

    @field_validator('closing')
    @classmethod
    def closing_length(cls, value):
        if len(value.split()) > 120:
            raise ValueError('closing exceeds 120 words')
        return value


class Judge(StrictModel):
    role_id: Literal['kant', 'mill', 'arendt']
    verdict: Literal['JUSTIFIED', 'NOT JUSTIFIED']
    main_principle: str = Field(min_length=1)
    reasons: list[Point] = Field(min_length=2)
    strongest_objection: str = Field(min_length=1)
    response: str = Field(min_length=1)
    doubt: str = Field(min_length=1)
    audit: SubmissionAudit


class Issue(StrictModel):
    code: str = Field(min_length=1)
    message: str = Field(min_length=1)
    path: str = Field(min_length=1)


class Validation(StrictModel):
    role_id: str
    valid: bool
    issues: list[Issue]
    attempts: int = Field(ge=0, le=3)
    semantic_status: Literal['not_run', 'passed', 'failed', 'error']


class RunResult(StrictModel):
    run_id: str
    mode: Literal['mock', 'live']
    status: Literal['completed', 'incomplete', 'failed']
    case_id: Literal['TRB-JS-001'] = 'TRB-JS-001'
    advocates: dict[str, Advocate]
    judges: dict[str, Judge]
    validations: dict[str, Validation]
    error: str | None
    audit: dict
    execution_state: Literal['PENDING', 'RUNNING', 'COMPLETED', 'PARTIAL_FAILURE', 'FAILED'] = 'PENDING'
    agent_states: dict[str, Literal['PENDING', 'RUNNING', 'COMPLETED', 'FAILED', 'SKIPPED']] = Field(default_factory=dict)
