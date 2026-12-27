import { parseSseBuffer } from '../src/services/sse';

const frame = (event: string, data: object) => `event: ${event}\ndata: ${JSON.stringify(data)}\n\n`;

describe('parseSseBuffer', () => {
  it('parses complete frames into typed events', () => {
    const buffer =
      frame('progress', { node: 'fishbone', label: 'Building fishbone' }) +
      frame('error', { message: 'boom' });

    const { events, rest } = parseSseBuffer(buffer);

    expect(events).toEqual([
      { event: 'progress', node: 'fishbone', label: 'Building fishbone' },
      { event: 'error', message: 'boom' },
    ]);
    expect(rest).toBe('');
  });

  it('keeps a partial trailing frame for the next chunk', () => {
    const full = frame('progress', { node: 'capa', label: 'CAPA' });

    const first = parseSseBuffer(full.slice(0, 20));
    const second = parseSseBuffer(first.rest + full.slice(20));

    expect(first.events).toEqual([]);
    expect(second.events).toHaveLength(1);
  });

  it('ignores frames without a data line', () => {
    expect(parseSseBuffer(': keep-alive\n\n').events).toEqual([]);
  });
});
