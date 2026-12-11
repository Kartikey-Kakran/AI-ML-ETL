SELECT
    COUNT(DISTINCT id) AS total_surveys,

    COUNT(
        DISTINCT CASE
            WHEN ready_for_survey = 'Yes'
            THEN id
        END
    ) AS valid_surveys,

    ROUND(
        100.0 *
        COUNT(
            DISTINCT CASE
                WHEN ready_for_survey = 'Yes'
                THEN id
            END
        )
        / NULLIF(COUNT(DISTINCT id), 0),
        2
    ) AS valid_survey_percentage

FROM survey_data_CP_2026_rep_all;