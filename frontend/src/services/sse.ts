import type { AnalysisEvent } from '../types/api';

interface ParsedFrames {
  events: AnalysisEvent[];
  /** Incomplete trailing text to prepend to the next chunk. */
  rest: string;
}

/** Splits an SSE buffer into complete events; keeps any partial frame in `rest`. */
export function parseSseBuffer(buffer: string): ParsedFrames {
  const frames = buffer.split('\n\n');
  const rest = frames.pop() ?? '';
  const events: AnalysisEvent[] = [];
  for (const frame of frames) {
    const dataLine = frame.split('\n').find((line) => line.startsWith('data: '));
    if (!dataLine) continue;
    const payload = JSON.parse(dataLine.slice('data: '.length)) as Record<string, unknown>;
    const name = frame.split('\n').find((line) => line.startsWith('event: '));
    events.push({ ...payload, event: name?.slice('event: '.length) } as AnalysisEvent);
  }
  return { events, rest };
}

/**
 * POSTs JSON and reads the server-sent event stream (EventSource only supports GET).
 * Calls `onEvent` for every event as soon as it arrives.
 */
export async function streamAnalysis(
  body: { text: string; filename?: string | null },
  onEvent: (event: AnalysisEvent) => void,
  signal?: AbortSignal,
): Promise<void> {
  const response = await fetch('/api/v1/analyze', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
    signal,
  });
  if (!response.ok || !response.body) {
    throw new Error(`Analysis request failed (${response.status}).`);
  }
  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = '';
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const parsed = parseSseBuffer(buffer);
    buffer = parsed.rest;
    parsed.events.forEach(onEvent);
  }
}
