-- Run this script after creating and selecting the CampusWifiAnalytics database.
IF OBJECT_ID(N'dbo.wifi_survey_responses', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.wifi_survey_responses (
        response_id INT NOT NULL PRIMARY KEY,
        location NVARCHAR(100) NOT NULL,
        device_type NVARCHAR(50) NOT NULL,
        speed_rating TINYINT NOT NULL
            CHECK (speed_rating BETWEEN 1 AND 5),
        reliability_rating TINYINT NOT NULL
            CHECK (reliability_rating BETWEEN 1 AND 5),
        satisfaction_rating TINYINT NOT NULL
            CHECK (satisfaction_rating BETWEEN 1 AND 5),
        issue_frequency NVARCHAR(50) NOT NULL,
        issue_type NVARCHAR(150) NOT NULL,
        time_period NVARCHAR(50) NOT NULL,
        student_year NVARCHAR(50) NOT NULL,
        comments NVARCHAR(MAX) NULL
    );
END;
GO
