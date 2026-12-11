SELECT
    DATE_TRUNC(
        'hour',
        CAST(actual_created_date AS TIMESTAMP)
    ) AS survey_hour,

    COUNT(DISTINCT id) AS total_surveys,

    COUNT(
        DISTINCT CASE
            WHEN ready_for_survey = 'Yes'
            THEN id
        END
    ) AS valid_surveys

FROM survey_data_CP_2026_rep_all

WHERE CAST(actual_created_date AS DATE) = CAST(? AS DATE)

GROUP BY survey_hour

ORDER BY survey_hour;