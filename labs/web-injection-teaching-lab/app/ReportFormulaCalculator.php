<?php
declare(strict_types=1);

final class ReportFormulaCalculator
{
    private const FUNCTIONS = [
        'sin' => 'sin', 'sinh' => 'sinh', 'cos' => 'cos', 'cosh' => 'cosh',
        'tan' => 'tan', 'tanh' => 'tanh', 'asin' => 'asin', 'asinh' => 'asinh',
        'acos' => 'acos', 'acosh' => 'acosh', 'atan' => 'atan', 'atanh' => 'atanh',
        'abs' => 'abs', 'exp' => 'exp', 'log10' => 'log10', 'deg2rad' => 'deg2rad',
        'rad2deg' => 'rad2deg', 'sqrt' => 'sqrt', 'ceil' => 'ceil', 'floor' => 'floor',
        'round' => 'round',
    ];

    private $tokens = [];
    private $position = 0;
    private $variables = [];

    public static function evaluateLegacy(string $formula, array $variables): float
    {
        $number = '(?:\d+(?:[,.]\d+)?|pi|π)';
        $operators = '[+\\/*\\^%-]';
        $parenthesis = '\\)|\\(';
        $field = '[A-Za-z_0-9]+';
        $functions = '(?:sinh?|cosh?|tanh?|abs|acosh?|asinh?|atanh?|exp|log10|deg2rad|rad2deg|sqrt|ceil|floor|round)';
        $specialTest = '(?:test\(([A-Za-z_0-9]+),([A-Za-z_0-9,]*)\))';

        if (preg_match_all("/($operators|$parenthesis)|($number)|($functions)|$specialTest|($field)/", $formula, $matches) === false) {
            throw new RuntimeException('Formula tokenization failed.');
        }

        $expression = '';
        foreach ($matches[0] as $key => $token) {
            if (!empty($matches[1][$key])) {
                $expression .= $matches[1][$key];
            } elseif (!empty($matches[2][$key]) || in_array($matches[2][$key], [0, '0'], true)) {
                $expression .= floatval($matches[2][$key]);
            } elseif (!empty($matches[3][$key])) {
                $expression .= $matches[3][$key];
            } elseif (!empty($matches[4][$key])) {
                $actual = $variables[$matches[4][$key]] ?? null;
                $expected = $matches[5][$key] ?? null;
                $expression .= ($actual == $expected) ? '1' : '0';
            } elseif (!empty($matches[6][$key])) {
                $expression .= floatval($variables[$matches[6][$key]] ?? 0);
            }
        }

        $expression = preg_replace('/\s+/', '', $expression);
        $validator = '/^((' . $number . '|' . $functions . '\s*\((?1)+\)|\((?1)+\))(?:' . $operators . '(?1))?)+$/';
        if (preg_match($validator, $expression) !== 1) {
            throw new RuntimeException('Legacy formula validation failed (PCRE error ' . preg_last_error() . ').');
        }

        $expression = preg_replace('!pi|π!', 'pi()', $expression);
        $value = 0.0;
        eval('$value = ' . $expression . ';');
        if (!is_numeric($value) || !is_finite((float) $value)) {
            throw new RuntimeException('Legacy formula returned a non-finite value.');
        }
        return (float) $value;
    }

    public function evaluateSafe(string $formula, array $variables): float
    {
        if ($formula === '' || strlen($formula) > 256) {
            throw new RuntimeException('Formula is empty or too long.');
        }
        $this->variables = $variables;
        $this->tokens = $this->tokenize($formula);
        $this->position = 0;
        $value = $this->parseExpression();
        if ($this->position !== count($this->tokens) || !is_finite($value)) {
            throw new RuntimeException('Formula contains an invalid expression.');
        }
        return $value;
    }

    private function tokenize(string $formula): array
    {
        $tokens = [];
        $depth = 0;
        $length = strlen($formula);
        for ($i = 0; $i < $length;) {
            $char = $formula[$i];
            if (ctype_space($char)) {
                $i++;
                continue;
            }
            if (ctype_digit($char) || $char === '.') {
                $start = $i;
                while ($i < $length && (ctype_digit($formula[$i]) || $formula[$i] === '.')) {
                    $i++;
                }
                $raw = substr($formula, $start, $i - $start);
                if (!is_numeric($raw)) {
                    throw new RuntimeException('Invalid number.');
                }
                $tokens[] = ['type' => 'number', 'value' => (float) $raw];
            } elseif (in_array($char, ['+', '-', '*', '/', '(', ')'], true)) {
                if ($char === '(' && ++$depth > 32) {
                    throw new RuntimeException('Formula nesting limit exceeded.');
                }
                if ($char === ')' && --$depth < 0) {
                    throw new RuntimeException('Unbalanced parentheses.');
                }
                $tokens[] = ['type' => 'operator', 'value' => $char];
                $i++;
            } elseif (ctype_alpha($char) || $char === '_') {
                $start = $i;
                while ($i < $length && (ctype_alnum($formula[$i]) || $formula[$i] === '_')) {
                    $i++;
                }
                $tokens[] = ['type' => 'name', 'value' => substr($formula, $start, $i - $start)];
            } else {
                throw new RuntimeException('Unexpected character in formula.');
            }
            if (count($tokens) > 128) {
                throw new RuntimeException('Formula contains too many tokens.');
            }
        }
        if ($depth !== 0) {
            throw new RuntimeException('Unbalanced parentheses.');
        }
        return $tokens;
    }

    private function peek(): ?array
    {
        return $this->tokens[$this->position] ?? null;
    }

    private function consume(): array
    {
        $token = $this->tokens[$this->position] ?? null;
        if ($token === null) {
            throw new RuntimeException('Unexpected end of formula.');
        }
        $this->position++;
        return $token;
    }

    private function parseExpression(): float
    {
        $value = $this->parseTerm();
        while (($token = $this->peek()) !== null && $token['type'] === 'operator' && in_array($token['value'], ['+', '-'], true)) {
            $operator = $this->consume()['value'];
            $right = $this->parseTerm();
            $value = $operator === '+' ? $value + $right : $value - $right;
        }
        return $value;
    }

    private function parseTerm(): float
    {
        $value = $this->parseFactor();
        while (($token = $this->peek()) !== null && $token['type'] === 'operator' && in_array($token['value'], ['*', '/'], true)) {
            $operator = $this->consume()['value'];
            $right = $this->parseFactor();
            if ($operator === '/' && $right == 0.0) {
                throw new RuntimeException('Division by zero.');
            }
            $value = $operator === '*' ? $value * $right : $value / $right;
        }
        return $value;
    }

    private function parseFactor(): float
    {
        $token = $this->consume();
        if ($token['type'] === 'number') {
            return (float) $token['value'];
        }
        if ($token['type'] === 'name') {
            if (!array_key_exists($token['value'], $this->variables)) {
                throw new RuntimeException('Unknown formula variable.');
            }
            return (float) $this->variables[$token['value']];
        }
        if ($token['type'] === 'operator' && $token['value'] === '(') {
            $value = $this->parseExpression();
            $close = $this->consume();
            if ($close['type'] !== 'operator' || $close['value'] !== ')') {
                throw new RuntimeException("Expected ')'.");
            }
            return $value;
        }
        if ($token['type'] === 'operator' && $token['value'] === '-') {
            return -$this->parseFactor();
        }
        if ($token['type'] === 'operator' && $token['value'] === '+') {
            return $this->parseFactor();
        }
        throw new RuntimeException('Unexpected formula token.');
    }
}
