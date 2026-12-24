<?php
declare(strict_types=1);

/**
 * Legacy report export job restored from serialized presets.
 * The destructor is intentionally unsafe for the object-injection lesson.
 */
class ReportExportJob
{
    public $title = 'Untitled report';
    public $format = 'text';
    public $outputPath = '';
    public $content = '';

    public function __destruct()
    {
        if (is_string($this->outputPath) && $this->outputPath !== '' && is_string($this->content)) {
            @file_put_contents($this->outputPath, $this->content);
        }
    }
}
