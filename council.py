#!/usr/bin/env python3
"""
council.py — Mixture-of-Agents (MoA) via OpenRouter

Zero dependencies beyond stdlib. Runs on Termux, Linux, macOS, Windows.

Usage:
  python council.py "Your question here"
  echo "Your question" | python council.py
  OPENROUTER_API_KEY=sk-or-... python council.py "question"
  python council.py --key sk-or-... --models google/gemini-2.0-flash-exp:free,meta-llama/llama-3.1-8b-instruct:free "question"
"""

import argparse
import json
import os
import sys
import threading
import time
import urllib.error
import urllib.request

DEFAULT_BASE_URL = 'https://openrouter.ai/api/v1/chat/completions'

DEFAULT_PROPOSERS = [
    'google/gemini-2.0-flash-exp:free',
    'meta-llama/llama-3.1-8b-instruct:free',
    'qwen/qwen3-8b:free',
]

DEFAULT_AGGREGATOR = 'google/gemini-2.0-flash-exp:free'

AGGREGATOR_SYSTEM = (
    'You are a response synthesizer. You received multiple independent responses '
    'to the same query from different AI assistants. Produce the single best answer by: '
    '1) Identifying the strongest, most accurate parts from each response. '
    '2) Resolving contradictions by favoring the most well-reasoned position. '
    '3) Combining complementary information into a coherent whole. '
    '4) Maintaining a clear, direct tone. '
    'Do NOT mention that multiple responses were consulted.'
)


def call_model(api_key, model, messages, base_url=DEFAULT_BASE_URL, timeout=120):
    body = json.dumps({
        'model': model,
        'messages': messages,
    }).encode()

    req = urllib.request.Request(
        base_url,
        data=body,
        headers={
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json',
            'HTTP-Referer': 'https://aionui.com',
            'X-Title': 'KaelusCore Council',
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode())
            return data['choices'][0]['message']['content']
    except urllib.error.HTTPError as e:
        body_text = e.read().decode() if e.fp else ''
        return f'[ERROR {e.code}] {body_text[:200]}'
    except Exception as e:
        return f'[ERROR] {e}'


def run_proposer(api_key, model, prompt, system_prompt, results, index, base_url, timeout):
    messages = []
    if system_prompt:
        messages.append({'role': 'system', 'content': system_prompt})
    messages.append({'role': 'user', 'content': prompt})

    start = time.time()
    content = call_model(api_key, model, messages, base_url, timeout)
    elapsed = time.time() - start

    results[index] = {
        'model': model,
        'content': content,
        'latency': round(elapsed, 1),
        'error': content.startswith('[ERROR'),
    }


def run_moa(api_key, prompt, proposers=None, aggregator=None,
            system_prompt=None, base_url=DEFAULT_BASE_URL,
            timeout=120, verbose=False):
    proposers = proposers or DEFAULT_PROPOSERS
    aggregator = aggregator or DEFAULT_AGGREGATOR

    if verbose:
        print(f'\n--- Proposers ({len(proposers)} models) ---', file=sys.stderr)

    results = [None] * len(proposers)
    threads = []
    for i, model in enumerate(proposers):
        if verbose:
            print(f'  [{i+1}] {model}', file=sys.stderr)
        t = threading.Thread(
            target=run_proposer,
            args=(api_key, model, prompt, system_prompt, results, i, base_url, timeout),
        )
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    if verbose:
        print('\n--- Proposals ---', file=sys.stderr)
        for r in results:
            status = 'FAIL' if r['error'] else f'{r["latency"]}s'
            print(f'  [{status}] {r["model"]}', file=sys.stderr)
            if not r['error']:
                preview = r['content'][:120].replace('\n', ' ')
                print(f'       {preview}...', file=sys.stderr)

    succeeded = [r for r in results if not r['error']]

    if not succeeded:
        return {
            'final': 'All proposer models failed.',
            'proposals': results,
            'aggregator_model': aggregator,
        }

    if len(succeeded) == 1:
        return {
            'final': succeeded[0]['content'],
            'proposals': results,
            'aggregator_model': aggregator,
        }

    proposal_block = '\n\n'.join(
        f'--- Response {i+1} ---\n{r["content"]}'
        for i, r in enumerate(succeeded)
    )

    agg_messages = [
        {'role': 'system', 'content': AGGREGATOR_SYSTEM},
        {
            'role': 'user',
            'content': (
                f'Original question:\n{prompt}\n\n'
                f'{proposal_block}\n\n'
                'Synthesize the best answer.'
            ),
        },
    ]

    if verbose:
        print(f'\n--- Aggregating with {aggregator} ---', file=sys.stderr)

    final = call_model(api_key, aggregator, agg_messages, base_url, timeout)

    return {
        'final': final,
        'proposals': results,
        'aggregator_model': aggregator,
    }


def main():
    parser = argparse.ArgumentParser(
        description='Mixture-of-Agents via OpenRouter',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='Set OPENROUTER_API_KEY env var or use --key.',
    )
    parser.add_argument('prompt', nargs='?', help='The question to ask')
    parser.add_argument('--key', '-k', help='OpenRouter API key')
    parser.add_argument(
        '--models', '-m',
        help=f'Comma-separated proposer models (default: {",".join(DEFAULT_PROPOSERS)})',
    )
    parser.add_argument(
        '--aggregator', '-a',
        default=DEFAULT_AGGREGATOR,
        help=f'Aggregator model (default: {DEFAULT_AGGREGATOR})',
    )
    parser.add_argument('--system', '-s', help='System prompt for proposers')
    parser.add_argument('--url', default=DEFAULT_BASE_URL, help='API base URL')
    parser.add_argument('--timeout', '-t', type=int, default=120, help='Request timeout seconds')
    parser.add_argument('--verbose', '-v', action='store_true', help='Show per-model details')
    parser.add_argument('--json', '-j', action='store_true', help='Output full JSON result')

    args = parser.parse_args()

    api_key = args.key or os.environ.get('OPENROUTER_API_KEY', '')
    if not api_key:
        print('Error: Set OPENROUTER_API_KEY or use --key', file=sys.stderr)
        sys.exit(1)

    prompt = args.prompt
    if not prompt:
        if not sys.stdin.isatty():
            prompt = sys.stdin.read().strip()
        if not prompt:
            print('Error: Provide a prompt as argument or via stdin', file=sys.stderr)
            sys.exit(1)

    proposers = args.models.split(',') if args.models else None

    result = run_moa(
        api_key=api_key,
        prompt=prompt,
        proposers=proposers,
        aggregator=args.aggregator,
        system_prompt=args.system,
        base_url=args.url,
        timeout=args.timeout,
        verbose=args.verbose,
    )

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(result['final'])


if __name__ == '__main__':
    main()
