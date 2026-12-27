import reducer, {
  addRow,
  applyAnalysis,
  loadInvestigation,
  markSaved,
  removeRow,
  setHeaderField,
  updateRow,
} from '../src/features/investigations/formSlice';
import type { InvestigationOut } from '../src/types/api';
import { analysisResult } from './fixtures';

const initial = reducer(undefined, { type: 'init' });
const populated = () => reducer(initial, applyAnalysis(analysisResult()));

describe('formSlice', () => {
  it('applyAnalysis fills the form and marks filled header fields as AI-sourced', () => {
    const state = populated();

    expect(state.form.batch_no).toBe('AT-2025-114');
    expect(state.fieldOrigin.batch_no).toBe('ai');
    expect(state.fieldOrigin.area).toBeUndefined();
    expect(state.warnings).toEqual(['Area was not found in the document.']);
  });

  it('applyAnalysis does not leak warnings into the saved payload', () => {
    expect(populated().form).not.toHaveProperty('warnings');
  });

  it('setHeaderField flips an AI field to edited and stores the new value', () => {
    const state = reducer(populated(), setHeaderField({ field: 'product', value: 'Rosuvastatin' }));

    expect(state.form.product).toBe('Rosuvastatin');
    expect(state.fieldOrigin.product).toBe('edited');
  });

  it('setHeaderField on a manually-entered field adds no badge', () => {
    const state = reducer(populated(), setHeaderField({ field: 'area', value: 'Block B' }));

    expect(state.fieldOrigin.area).toBeUndefined();
  });

  it('setHeaderField with empty string stores null', () => {
    const state = reducer(populated(), setHeaderField({ field: 'product', value: '' }));

    expect(state.form.product).toBeNull();
  });

  it('updateRow changes the row and marks an AI row as user-reviewed', () => {
    const state = reducer(
      populated(),
      updateRow({ list: 'root_causes', index: 0, patch: { status: 'confirmed' } }),
    );

    expect(state.form.root_causes[0].status).toBe('confirmed');
    expect(state.form.root_causes[0].origin).toBe('user');
  });

  it('addRow appends a blank user row with the next why level', () => {
    const state = reducer(populated(), addRow({ list: 'why_steps' }));

    expect(state.form.why_steps).toHaveLength(2);
    expect(state.form.why_steps[1]).toMatchObject({ level: 2, origin: 'user' });
  });

  it('addRow for fishbone uses the requested category', () => {
    const state = reducer(
      populated(),
      addRow({ list: 'fishbone_causes', fishboneCategory: 'material' }),
    );

    expect(state.form.fishbone_causes[1].category).toBe('material');
  });

  it('removeRow deletes only the targeted row', () => {
    const withTwo = reducer(populated(), addRow({ list: 'capa_actions' }));

    const state = reducer(withTwo, removeRow({ list: 'capa_actions', index: 0 }));

    expect(state.form.capa_actions).toHaveLength(1);
    expect(state.form.capa_actions[0].origin).toBe('user');
  });

  it('loadInvestigation keeps server ids out of the draft and clears AI markers', () => {
    const saved = {
      ...analysisResult(),
      id: 'abc',
      rca_number: 'RCA-2025-AAAAAA',
      created_at: '2025-11-03T00:00:00Z',
      updated_at: '2025-11-03T00:00:00Z',
    } as InvestigationOut;

    const state = reducer(populated(), loadInvestigation(saved));

    expect(state.id).toBe('abc');
    expect(state.rcaNumber).toBe('RCA-2025-AAAAAA');
    expect(state.form).not.toHaveProperty('id');
    expect(state.fieldOrigin).toEqual({});
  });
});

describe('formSlice save notice', () => {
  it('markSaved sets a confirmation that survives loading the saved record', () => {
    const saved = reducer(populated(), markSaved({ id: 'abc', rcaNumber: 'RCA-2026-X' }));
    const loaded = reducer(
      saved,
      loadInvestigation({
        ...analysisResult(),
        id: 'abc',
        rca_number: 'RCA-2026-X',
        created_at: '',
        updated_at: '',
      } as InvestigationOut),
    );

    expect(saved.saveNotice).toBe('Saved as RCA-2026-X.');
    expect(loaded.saveNotice).toBe('Saved as RCA-2026-X.');
  });

  it('any edit clears the confirmation', () => {
    const saved = reducer(populated(), markSaved({ id: 'abc', rcaNumber: 'RCA-2026-X' }));

    expect(reducer(saved, setHeaderField({ field: 'area', value: 'B' })).saveNotice).toBeNull();
    expect(reducer(saved, addRow({ list: 'capa_actions' })).saveNotice).toBeNull();
    expect(
      reducer(saved, updateRow({ list: 'why_steps', index: 0, patch: { answer: 'x' } })).saveNotice,
    ).toBeNull();
  });
});
