import React, { useEffect } from "react";

const SURVEY_URL = "http://take-survey.heal.ttp/index.php/552933?lang=en";

export default function TakeSurvey() {
  useEffect(() => {
    window.location.replace(SURVEY_URL);
  }, []);

  return null;
}
