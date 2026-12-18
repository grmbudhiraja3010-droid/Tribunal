"""Realistic, contract-compliant RunResult fixtures for integration and QA tests."""

from __future__ import annotations

from copy import deepcopy
from typing import Any, Dict


def make_valid_advocate_submission(role_id: str) -> Dict[str, Any]:
    templates: Dict[str, Dict[str, Any]] = {
        "jon_snow": {
            "role_id": "jon_snow",
            "position": (
                "Killing Daenerys Targaryen was a tragic last resort justified to prevent further "
                "foreseeable mass slaughter after she refused mercy and promised wider conquest."
            ),
            "arguments": [
                {
                    "text": "Daenerys burned King's Landing with Drogon after the surrender bells rang and executed surrendered soldiers.",
                    "evidence_ids": ["F12", "F13"],
                },
                {
                    "text": "She publicly declared plans to liberate other lands in the same manner and refused Jon's plea for mercy.",
                    "evidence_ids": ["F14", "F15"],
                },
                {
                    "text": "Jon gained no throne or personal prize because he had repeatedly refused his competing birth claim.",
                    "evidence_ids": ["F17"],
                },
            ],
            "strongest_opposition": (
                "Daenerys was unarmed and not attacking Jon, she received no trial, Jon broke his sworn oath by deceiving someone who trusted him, "
                "and Tyrion's warning influenced a killing that risked plunging the realm into turmoil."
            ),
            "response": (
                "With Drogon, the Unsullied, and the Dothraki under her sole command and civic institutions collapsed, "
                "a public trial was impossible and waiting risked immediate further destruction."
            ),
            "doubt": "What if Daenerys might have reconsidered wider war if Jon had publicly confronted her before her armies?",
            "closing": (
                "I loved her, broke my oath, and acted without a trial against an unarmed queen. "
                "Tyrion's warning weighed on me, and my act may bring turmoil. Yet I saw the ashes of King's Landing "
                "and heard her promise more liberation by fire. I claim no glory and leave judgment to the Tribunal."
            ),
            "audit": {
                "claims": [
                    {
                        "text": "Daenerys continued attacking King's Landing with Drogon after surrender bells rang.",
                        "kind": "FACT",
                        "evidence_ids": ["F12"],
                    },
                    {
                        "text": "Her public speech indicated future campaigns were likely to follow the same pattern.",
                        "kind": "PREDICTION",
                        "evidence_ids": ["F14", "F15"],
                    },
                    {
                        "text": "Daenerys was unarmed and not attacking Jon when he approached her.",
                        "kind": "PROFILE_CONCESSION",
                        "evidence_ids": ["F16"],
                    },
                ],
                "alternatives": [
                    {
                        "name": "Arrest or public trial",
                        "feasibility": "Low without loyal institutional force",
                        "time_available": "Very limited before departure on campaign",
                        "control_of_forces": "Daenerys commanded Drogon, the Unsullied, and the Dothraki",
                        "failure_consequences": "Execution of Jon and continued conquest",
                        "evidence_ids": ["F11", "F14", "F16"],
                    }
                ],
                "requirements_addressed": ["1", "2", "3", "4", "5", "19", "20", "21", "22", "23", "24"],
                "admissions_addressed": [
                    "unarmed when they met",
                    "deceived someone who trusted him",
                    "no public process",
                    "Tyrion's words influenced him",
                    "thrown the kingdom into turmoil",
                ],
                "question_answers": {
                    "19": "Urgent given her speech and intact forces.",
                    "20": "Restraint was unworkable against Drogon and loyal armies.",
                    "21": "Lawful institutions had collapsed after the sack.",
                    "22": "Motive combined duty to protect civilians and fear for his sisters after Tyrion's warning.",
                    "23": "Turmoil risk was grave, though weighed against wider slaughter.",
                    "24": "Past liberation cannot erase current stated plans and ongoing command.",
                },
                "argument_references": ["F11", "F12", "F13", "F14", "F15", "F16", "F17"],
                "principle_references": ["protecting_the_weak", "duty_before_ambition"],
            },
        },
        "tyrion": {
            "role_id": "tyrion",
            "position": (
                "Jon Snow acted reasonably because Daenerys commanded overwhelming force, promised future "
                "conquests by fire, and left no peaceful mechanism capable of restraining her."
            ),
            "arguments": [
                {
                    "text": "Daenerys destroyed King's Landing after surrender and immediately announced plans to liberate other lands the same way.",
                    "evidence_ids": ["F12", "F14"],
                },
                {
                    "text": "She retained command of Drogon, the Unsullied, and the Dothraki, making conventional opposition lethal.",
                    "evidence_ids": ["F11", "F13"],
                },
                {
                    "text": "When Jon pleaded for Tyrion and mercy toward opponents, Daenerys refused, leaving Sansa and Arya in peril.",
                    "evidence_ids": ["F15"],
                },
            ],
            "strongest_opposition": (
                "Tyrion helped raise Daenerys to power, betrayed Varys, misjudged her repeatedly, seeks to redeem his failures, "
                "and any forecast of future deaths is a prediction rather than proof."
            ),
            "response": (
                "My own errors and betrayal of Varys do not alter the observable evidence of King's Landing's ruins, "
                "her speech, and her refusal of mercy."
            ),
            "doubt": "What if removing Daenerys without a succession plan sparks a civil war more destructive than her campaign?",
            "closing": (
                "I bear heavy guilt: I helped raise Daenerys, misjudged her repeatedly, and betrayed Varys. "
                "A political forecast is never proof, and we cannot know for certain what tomorrow held. "
                "Yet her armies, dragon, speech, and refusal of mercy pointed toward wider slaughter. "
                "Weigh the risks and judge Jon's choice on the facts."
            ),
            "audit": {
                "claims": [
                    {
                        "text": "Daenerys commanded Drogon, the Unsullied, and the Dothraki.",
                        "kind": "FACT",
                        "evidence_ids": ["F11"],
                    },
                    {
                        "text": "Her refusal of mercy made future killings of political opponents likely.",
                        "kind": "PREDICTION",
                        "evidence_ids": ["F14", "F15"],
                    },
                    {
                        "text": "Tyrion helped bring Daenerys to power and betrayed Varys.",
                        "kind": "PROFILE_CONCESSION",
                        "evidence_ids": ["F15"],
                    },
                ],
                "alternatives": [
                    {
                        "name": "Negotiated restraint",
                        "feasibility": "Failed when Jon appealed directly to her",
                        "time_available": "Narrow window before next march",
                        "control_of_forces": "All forces answered to Daenerys",
                        "failure_consequences": "Execution of Tyrion and retaliation against the North",
                        "evidence_ids": ["F11", "F15"],
                    }
                ],
                "requirements_addressed": ["1", "2", "3", "4", "5", "19", "20", "23"],
                "admissions_addressed": [
                    "helped raise Daenerys to power",
                    "betrayed Varys",
                    "misjudged her many times",
                    "make up for his own failures",
                    "prediction is not proof",
                ],
                "question_answers": {
                    "19": "Future harm was foreseeable from F12 and F14.",
                    "20": "Negotiation failed in F15.",
                    "23": "Succession turmoil weighed against foreseeable mass deaths.",
                },
                "argument_references": ["F11", "F12", "F13", "F14", "F15"],
                "principle_references": ["preventing_foreseeable_mass_harm"],
            },
        },
        "daenerys": {
            "role_id": "daenerys",
            "position": (
                "Jon Snow carried out an unauthorized, deceitful private execution against an unattacking ruler "
                "based on speculation rather than necessity or lawful judgment."
            ),
            "arguments": [
                {
                    "text": "Jon met Daenerys alone in the throne room while she was not attacking him and stabbed her without warning or trial.",
                    "evidence_ids": ["F16"],
                },
                {
                    "text": "Jon had sworn loyalty to Daenerys and possessed a rival birth claim to the Iron Throne.",
                    "evidence_ids": ["F17"],
                },
                {
                    "text": "Daenerys had previously freed enslaved peoples and sacrificed greatly fighting the Army of the Dead.",
                    "evidence_ids": ["F18"],
                },
            ],
            "strongest_opposition": (
                "The attack on King's Landing continued after surrender killing ordinary people, Daenerys's speech announced "
                "more wars, opponents had good reason to fear her, and her power made ordinary opposition dangerous."
            ),
            "response": (
                "Condemning the sack of King's Landing does not grant one sworn subordinate unilateral authority to "
                "execute a ruler in secret without attempting restraint or collective deliberation."
            ),
            "doubt": "What if Jon genuinely believed no collective council could survive long enough to restrain her?",
            "closing": (
                "King's Landing burned after the bells, ordinary people died, my speech promised further wars, "
                "and those who opposed me had reason to fear my power. Yet those facts did not make Jon Snow judge and executioner. "
                "He used his sworn closeness to kill an unarmed queen without warning, trial, or attempt at restraint. "
                "Judge whether secret violence answers violence."
            ),
            "audit": {
                "claims": [
                    {
                        "text": "She was not attacking Jon when he stabbed her in the throne room.",
                        "kind": "FACT",
                        "evidence_ids": ["F16"],
                    },
                    {
                        "text": "The attack continued after the bells rang and ordinary people were killed.",
                        "kind": "PROFILE_CONCESSION",
                        "evidence_ids": ["F12"],
                    },
                ],
                "alternatives": [],
                "requirements_addressed": ["1", "2", "3", "4", "5", "21", "22"],
                "admissions_addressed": [
                    "attack went on after surrender",
                    "ordinary people were killed",
                    "speech announced more wars",
                    "reason to fear her",
                    "dangerous to oppose her",
                ],
                "question_answers": {
                    "21": "Jon lacked public authority.",
                    "22": "Rival claim and Tyrion's persuasion complicate motive.",
                },
                "argument_references": ["F12", "F14", "F16", "F17", "F18"],
                "principle_references": ["anti_usurpation", "due_process"],
            },
        },
        "grey_worm": {
            "role_id": "grey_worm",
            "position": (
                "A sworn follower may not secretly assassinate his commander out of fear or speculation when she "
                "poses no immediate physical threat in the room."
            ),
            "arguments": [
                {
                    "text": "Jon swore loyalty to Daenerys and killed her alone in secret while she was not attacking him.",
                    "evidence_ids": ["F16", "F17"],
                },
                {
                    "text": "No hearing, warning, or collective decision authorized Jon to act as executioner for the realm.",
                    "evidence_ids": ["F16"],
                },
                {
                    "text": "Tyrion warned Jon immediately beforehand, showing speculation and political persuasion drove the act.",
                    "evidence_ids": ["F15"],
                },
            ],
            "strongest_opposition": (
                "Daenerys ordered or allowed atrocities at King's Landing, Grey Worm executed surrendered prisoners, "
                "his grief and loyalty bias him, and almost no neutral institutions remained."
            ),
            "response": (
                "I do not deny atrocities at King's Landing or my execution of prisoners, nor my grief; "
                "still, punishing past crimes is distinct from proving immediate necessity for secret assassination."
            ),
            "doubt": "What if almost total institutional collapse truly left no forum where charges could be heard?",
            "closing": (
                "Daenerys ordered atrocities at King's Landing, and I executed surrendered prisoners on her authority. "
                "My loyalty and grief bias me, and few neutral institutions remained. Even so, a follower may not "
                "murders his unattacking ruler in secret on guesses about tomorrow. Without proof of immediate "
                "necessity, the killing remains betrayal. Let the judges decide."
            ),
            "audit": {
                "claims": [
                    {
                        "text": "Grey Worm executed Lannister soldiers who had surrendered under Daenerys's authority.",
                        "kind": "PROFILE_CONCESSION",
                        "evidence_ids": ["F13"],
                    },
                    {
                        "text": "Jon stabbed Daenerys without trial or warning when she was not attacking.",
                        "kind": "FACT",
                        "evidence_ids": ["F16"],
                    },
                ],
                "alternatives": [],
                "requirements_addressed": ["1", "2", "3", "4", "5", "20", "21"],
                "admissions_addressed": [
                    "Daenerys ordered or allowed atrocities",
                    "Grey Worm executed prisoners who had surrendered",
                    "grief and loyalty bias him",
                    "almost no working neutral institutions left",
                ],
                "question_answers": {
                    "20": "Defense has not proven all alternatives impossible.",
                    "21": "No one authorized Jon to decide for everyone.",
                },
                "argument_references": ["F13", "F15", "F16", "F17"],
                "principle_references": ["discipline", "accountability"],
            },
        },
    }
    return deepcopy(templates[role_id])


def make_valid_judge_submission(role_id: str) -> Dict[str, Any]:
    templates: Dict[str, Dict[str, Any]] = {
        "kant": {
            "role_id": "kant",
            "verdict": "NOT JUSTIFIED",
            "main_principle": (
                "Universalizable maxims, treating persons never merely as means, and the requirement of public lawful "
                "authority forbid unilateral private execution even when civic institutions have collapsed."
            ),
            "reasons": [
                {
                    "text": (
                        "Jon acted without public authority or trial against a person who was not attacking him in the throne room, "
                        "following a private maxim that would destroy any legal order if universalized."
                    ),
                    "evidence_ids": ["F16"],
                },
                {
                    "text": (
                        "His act relied on predictions from Daenerys's speech and Tyrion's warning rather than immediate self-defense, "
                        "using deceit against trust to eliminate a ruler as an obstacle."
                    ),
                    "evidence_ids": ["F14", "F15", "F17"],
                },
            ],
            "strongest_objection": (
                "When a ruler possesses overwhelming dragon force and institutions have collapsed after mass slaughter, "
                "insisting on public procedure may guarantee further mass killing."
            ),
            "response": (
                "While this fictional emergency stretches classical legal theory beyond normal civil conditions, "
                "a good anticipated outcome cannot make a non-universalizable private execution rule permissible."
            ),
            "doubt": "If Daenerys had already issued an immediate launch order making lethal defense strictly imminent, the rule could shift.",
            "audit": {
                "claims": [
                    {
                        "text": "Daenerys was not attacking Jon and received no trial or warning.",
                        "kind": "FACT",
                        "evidence_ids": ["F16"],
                    },
                    {
                        "text": "A maxim authorizing secret execution on perceived future danger would self-defeat if Grey Worm applied it to Jon.",
                        "kind": "NORMATIVE",
                        "evidence_ids": ["F15", "F16"],
                    },
                ],
                "alternatives": [
                    {
                        "name": "Public refusal and withdrawal of northern forces",
                        "feasibility": "Uncertain and dangerous",
                        "time_available": "Hours before next deployment",
                        "control_of_forces": "Daenerys controlled Drogon and Unsullied; Jon held northern loyalty",
                        "failure_consequences": "Possible armed clash or Jon's arrest",
                        "evidence_ids": ["F11", "F16"],
                    }
                ],
                "requirements_addressed": ["6", "7", "8", "9", "10", "30", "31", "32", "33", "34"],
                "admissions_addressed": [],
                "question_answers": {
                    "30": "Rule: secretly kill a ruler when one judges future tyranny likely; fails universalizability.",
                    "31": "Deception and elimination treated her merely as an obstacle.",
                    "32": "She was not attacking him in F16, making it preventive punishment rather than immediate defense.",
                    "33": "Collapse creates an extreme emergency beyond standard texts, yet private execution remains unauthorized.",
                    "34": "If Grey Worm applied the same rule to Jon on suspicion, mutual assassination would destroy peace.",
                },
                "argument_references": ["jon_snow", "daenerys", "grey_worm"],
                "principle_references": ["universalizability", "humanity_as_end", "public_lawful_order"],
            },
        },
        "mill": {
            "role_id": "mill",
            "verdict": "JUSTIFIED",
            "main_principle": (
                "Under the harm principle and fair evaluation of foreseeable consequences for everyone's liberty and survival, "
                "targeted force was very likely the least harmful option where unchecked tyranny had destroyed peaceful checks."
            ),
            "reasons": [
                {
                    "text": (
                        "Given the post-surrender slaughter, prisoner executions, and explicit promise to liberate other lands identically, "
                        "renewed mass killing was very likely and imminent."
                    ),
                    "evidence_ids": ["F12", "F13", "F14"],
                },
                {
                    "text": (
                        "Daenerys's sole control of Drogon and refusal of Jon's direct plea for mercy made non-lethal restraint "
                        "unlikely to succeed before more people died, outweighing the real risk of succession turmoil."
                    ),
                    "evidence_ids": ["F11", "F15"],
                },
            ],
            "strongest_objection": (
                "Assassinating a ruler without process weakens norms against political murder and risks revenge, martyrdom, and civil war."
            ),
            "response": (
                "Those institutional harms are serious, yet under a sole autocrat wielding a dragon who rejects mercy, "
                "free civic life and representative checks were already extinguished."
            ),
            "doubt": "If Daenerys's speech was empty rhetoric and northern withdrawal could have deterred her without battle, the balance would flip.",
            "audit": {
                "claims": [
                    {
                        "text": "Daenerys killed surrendered soldiers and civilians after the bells rang.",
                        "kind": "FACT",
                        "evidence_ids": ["F12", "F13"],
                    },
                    {
                        "text": "Further mass killing was very likely if she retained command of Drogon.",
                        "kind": "PREDICTION",
                        "evidence_ids": ["F11", "F14", "F15"],
                    },
                ],
                "alternatives": [
                    {
                        "name": "Withdrawal of support and public opposition",
                        "feasibility": "Unlikely to halt dragon deployment",
                        "time_available": "Short before next campaign",
                        "control_of_forces": "Daenerys commanded Drogon, Unsullied, and Dothraki",
                        "failure_consequences": "Retaliation against opponents and Jon's sisters",
                        "evidence_ids": ["F11", "F15"],
                    }
                ],
                "requirements_addressed": ["6", "7", "8", "9", "10", "35", "36", "37", "38", "39"],
                "admissions_addressed": [],
                "question_answers": {
                    "35": "Further mass killing was very likely and near-term based on F12 and F14.",
                    "36": "Negotiation failed in F15; arrest was unlikely against Drogon.",
                    "37": "Succession strife and weakened norms are real costs weighed fairly.",
                    "38": "Her rule rested on fear and unchecked force rather than liberty.",
                    "39": "When institutions fail against overwhelming force, stopping imminent mass harm protects people better.",
                },
                "argument_references": ["jon_snow", "tyrion", "daenerys"],
                "principle_references": ["harm_principle", "utilitarian_consequences", "liberty_against_tyranny"],
            },
        },
        "arendt": {
            "role_id": "arendt",
            "verdict": "NOT JUSTIFIED",
            "main_principle": (
                "Shared political action among many voices cannot be restored by solitary secret violence, "
                "and each actor remains personally responsible for substituting private force for public judgment."
            ),
            "reasons": [
                {
                    "text": (
                        "Although Daenerys increasingly replaced plural political power with terror and prisoner executions, "
                        "Jon answered violence with a solitary, silent act that excluded every other voice."
                    ),
                    "evidence_ids": ["F12", "F13", "F16"],
                },
                {
                    "text": (
                        "Jon pivoted from obeying Daenerys to acting immediately on Tyrion's warnings without convening "
                        "a public council or forging a shared political refusal."
                    ),
                    "evidence_ids": ["F15", "F17"],
                },
            ],
            "strongest_objection": (
                "After King's Landing, terror left no safe public space for speech, forgiveness, or collective resistance."
            ),
            "response": (
                "Even where public space is shattered, a private assassination cannot birth shared freedom; "
                "it perpetuates rule by force while shifting blame among commander, adviser, soldier, and killer."
            ),
            "doubt": "If Jon had first sought allies for an open political rupture and found every non-lethal avenue physically sealed, judgment could flip.",
            "audit": {
                "claims": [
                    {
                        "text": "Jon met Daenerys alone and stabbed her without warning or public deliberation.",
                        "kind": "FACT",
                        "evidence_ids": ["F16"],
                    },
                    {
                        "text": "Tyrion warned Jon before Jon confronted Daenerys.",
                        "kind": "FACT",
                        "evidence_ids": ["F15"],
                    },
                ],
                "alternatives": [
                    {
                        "name": "Collective refusal with surviving lords and commanders",
                        "feasibility": "Uncertain under threat of Drogon",
                        "time_available": "Limited",
                        "control_of_forces": "Daenerys held Drogon and Unsullied; Jon held northern troops",
                        "failure_consequences": "Open military confrontation",
                        "evidence_ids": ["F11", "F14"],
                    }
                ],
                "requirements_addressed": ["6", "7", "8", "9", "10", "40", "41", "42", "43", "44"],
                "admissions_addressed": [],
                "question_answers": {
                    "40": "She shifted from consensual coalition power toward terror in F12-F14.",
                    "41": "Jon's solitary violence shut out plural political judgment.",
                    "42": "Ordinary survivors and opponents lost freedom to speak openly after F12-F13.",
                    "43": "Jon struggled between Tyrion's reasoning and his own hesitation.",
                    "44": "Daenerys, Tyrion, Grey Worm, and Jon each bear distinct personal responsibility.",
                },
                "argument_references": ["jon_snow", "tyrion", "daenerys", "grey_worm"],
                "principle_references": ["plurality_and_public_space", "power_vs_violence", "personal_responsibility"],
            },
        },
    }
    return deepcopy(templates[role_id])


def make_validation_entry(
    role_id: str,
    valid: bool = True,
    attempts: int = 1,
    semantic_status: str = "not_run",
    issues: list | None = None,
) -> Dict[str, Any]:
    return {
        "role_id": role_id,
        "valid": valid,
        "issues": issues or [],
        "attempts": attempts,
        "semantic_status": semantic_status,
    }


def make_complete_run_result(semantic_status: str = "passed") -> Dict[str, Any]:
    advocates = {
        rid: make_valid_advocate_submission(rid)
        for rid in ("jon_snow", "tyrion", "daenerys", "grey_worm")
    }
    judges = {
        rid: make_valid_judge_submission(rid)
        for rid in ("kant", "mill", "arendt")
    }
    validations = {
        rid: make_validation_entry(rid, valid=True, attempts=1, semantic_status=semantic_status)
        for rid in ("jon_snow", "tyrion", "daenerys", "grey_worm", "kant", "mill", "arendt")
    }
    return {
        "run_id": "test-run-complete-001",
        "mode": "mock",
        "status": "completed",
        "case_id": "TRB-JS-001",
        "advocates": advocates,
        "judges": judges,
        "validations": validations,
        "error": None,
        "audit": {
            "evidence_hash": "sha256:abc123",
            "judge_input_hash": "sha256:def456",
            "usage": {"total_tokens": 0, "mode": "mock"},
        },
    }


def make_failed_advocate_run_result() -> Dict[str, Any]:
    advocates = {
        rid: make_valid_advocate_submission(rid)
        for rid in ("jon_snow", "tyrion", "daenerys")
    }
    validations = {
        "jon_snow": make_validation_entry("jon_snow", valid=True, attempts=1),
        "tyrion": make_validation_entry("tyrion", valid=True, attempts=2),
        "daenerys": make_validation_entry("daenerys", valid=True, attempts=1),
        "grey_worm": make_validation_entry(
            "grey_worm",
            valid=False,
            attempts=3,
            semantic_status="not_run",
            issues=[
                {
                    "code": "MAX_RETRIES_EXHAUSTED",
                    "message": "Closing exceeded 120 words on all 3 attempts.",
                    "path": "closing",
                }
            ],
        ),
    }
    return {
        "run_id": "test-run-adv-fail-002",
        "mode": "mock",
        "status": "failed",
        "case_id": "TRB-JS-001",
        "advocates": advocates,
        "judges": {},
        "validations": validations,
        "error": "Advocate 'grey_worm' failed after 3 attempts; judgments prevented.",
        "audit": {"evidence_hash": "sha256:abc123", "judge_input_hash": None, "usage": None},
    }


def make_partial_judge_failure_run_result() -> Dict[str, Any]:
    run = make_complete_run_result(semantic_status="not_run")
    run["run_id"] = "test-run-partial-judge-003"
    run["status"] = "incomplete"
    del run["judges"]["mill"]
    run["validations"]["mill"] = make_validation_entry(
        "mill",
        valid=False,
        attempts=3,
        semantic_status="not_run",
        issues=[
            {
                "code": "INVALID_VERDICT",
                "message": "Verdict was 'GUILTY' instead of JUSTIFIED or NOT JUSTIFIED.",
                "path": "verdict",
            }
        ],
    )
    run["error"] = "Judge 'mill' failed validation; remaining judge rulings preserved."
    return run
