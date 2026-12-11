SELECT
    b.district_id,

    b.disrtictName AS district_name,

    COUNT(DISTINCT s.id) AS total_surveys,

    COUNT(
        DISTINCT CASE
            WHEN s.ready_for_survey = 'Yes'
            THEN s.id
        END
    ) AS valid_surveys,

    ROUND(
        100.0 *
        COUNT(
            DISTINCT CASE
                WHEN s.ready_for_survey = 'Yes'
                THEN s.id
            END
        )
        / NULLIF(COUNT(DISTINCT s.id), 0),
        2
    ) AS valid_percentage

FROM booth_mapping AS b

LEFT JOIN survey_data_CP_2026_rep_all AS s
    ON b.id = s.booth_id

GROUP BY
    b.district_id,
    b.disrtictName

ORDER BY valid_surveys DESC;