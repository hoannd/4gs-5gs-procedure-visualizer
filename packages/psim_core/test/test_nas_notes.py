from psim_core.model.nas_notes import CipheredReason, NASNotes
from psim_core.test.pipeline_samples import PLAIN_MANIFEST

NOTES = NASNotes.from_document(
    {
        "schema_version": 1,
        "manifest_id": PLAIN_MANIFEST.manifest_id,
        "notes": [
            {"frame": 1, "reason": None},
            {"frame": 2, "message": 0, "reason": None},
            {"frame": 2, "message": 1, "reason": "nas_no_key"},
        ],
    }
)


def test_given_note_about_frame_when_asked_then_same_for_each_message() -> None:
    notes = NOTES.select_frame(1)

    assert [notes.find_reason(place) for place in (0, 1)] == [None, None]


def test_given_note_for_each_ue_when_asked_then_place_decides() -> None:
    notes = NOTES.select_frame(2)

    assert [notes.find_reason(place) for place in (0, 1, 2)] == [
        None,
        CipheredReason.NO_KEY,
        CipheredReason.NO_CONTEXT,
    ]


def test_given_no_note_when_asked_then_no_context_is_known() -> None:
    reason = NOTES.select_frame(3).find_reason(0)

    assert reason is CipheredReason.NO_CONTEXT
