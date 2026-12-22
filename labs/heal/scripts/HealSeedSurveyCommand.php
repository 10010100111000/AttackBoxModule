<?php

Yii::app()->loadHelper('admin/import');
require_once(APPPATH . 'helpers/replacements_helper.php');
require_once(APPPATH . 'helpers/expressions/em_manager_helper.php');
require_once(APPPATH . 'helpers/expressions/em_core_helper.php');
require_once(APPPATH . 'helpers/admin/activate_helper.php');

class HealSeedSurveyCommand extends CConsoleCommand
{
    public function run($args)
    {
        Yii::import('application.helpers.common_helper', true);

        if (empty($args[0]) || !is_file($args[0])) {
            throw new RuntimeException('Usage: healseedsurvey <survey.lss>');
        }

        Yii::app()->session->add('loginID', 1);
        $result = importSurveyFile($args[0], false, 'Heal Feedback Survey', 552933);
        if (!is_array($result) || empty($result['newsid'])) {
            throw new RuntimeException('LimeSurvey survey import failed: ' . json_encode($result));
        }

        $survey = Survey::model()->findByPk((int) $result['newsid']);
        if (empty($survey)) {
            throw new RuntimeException('Imported LimeSurvey survey could not be loaded.');
        }

        $activation = (new SurveyActivator($survey))->activate();
        if (!isset($activation['status']) || $activation['status'] !== 'OK') {
            throw new RuntimeException('LimeSurvey survey activation failed: ' . json_encode($activation));
        }

        echo (string) $survey->sid;
    }
}
