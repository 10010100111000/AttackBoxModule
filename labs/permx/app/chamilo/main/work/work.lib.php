<?php
/**
 * Work submission helpers referenced by the upstream BigUpload component.
 * The PermX portal only uses the unsupported-browser upload endpoint, but the
 * library is kept loadable so the pinned component remains self-contained.
 */

if (!function_exists('get_work_data_by_id')) {
    function get_work_data_by_id(int $id): array
    {
        return ['id' => $id, 'title' => ''];
    }
}

if (!function_exists('processWorkForm')) {
    function processWorkForm(mixed ...$arguments): array
    {
        return ['status' => true];
    }
}
