import { createApi, fetchBaseQuery } from '@reduxjs/toolkit/query/react';

import type {
  IngestResponse,
  InvestigationDraft,
  InvestigationOut,
  InvestigationSummary,
} from '../types/api';

interface ErrorEnvelope {
  error?: { code: string; message: string };
  detail?: unknown;
}

/** Normalises the backend's `{error: {message}}` envelope into a plain string. */
export function errorMessage(error: unknown): string {
  const data = (error as { data?: ErrorEnvelope })?.data;
  if (data?.error?.message) return data.error.message;
  if (typeof data?.detail === 'string') return data.detail;
  if (Array.isArray(data?.detail)) return 'Some fields are invalid. Please check the form.';
  return 'Something went wrong. Please try again.';
}

export const api = createApi({
  reducerPath: 'api',
  baseQuery: fetchBaseQuery({ baseUrl: '/api/v1' }),
  tagTypes: ['Investigation'],
  endpoints: (build) => ({
    listInvestigations: build.query<InvestigationSummary[], void>({
      query: () => '/investigations',
      providesTags: ['Investigation'],
    }),
    getInvestigation: build.query<InvestigationOut, string>({
      query: (id) => `/investigations/${id}`,
      providesTags: ['Investigation'],
    }),
    createInvestigation: build.mutation<InvestigationOut, InvestigationDraft>({
      query: (body) => ({ url: '/investigations', method: 'POST', body }),
      invalidatesTags: ['Investigation'],
    }),
    updateInvestigation: build.mutation<InvestigationOut, { id: string; body: InvestigationDraft }>(
      {
        query: ({ id, body }) => ({ url: `/investigations/${id}`, method: 'PUT', body }),
        invalidatesTags: ['Investigation'],
      },
    ),
    deleteInvestigation: build.mutation<void, string>({
      query: (id) => ({ url: `/investigations/${id}`, method: 'DELETE' }),
      invalidatesTags: ['Investigation'],
    }),
    ingestFile: build.mutation<IngestResponse, File>({
      query: (file) => {
        const body = new FormData();
        body.append('file', file);
        return { url: '/ingest', method: 'POST', body };
      },
    }),
  }),
});

export const {
  useListInvestigationsQuery,
  useGetInvestigationQuery,
  useCreateInvestigationMutation,
  useUpdateInvestigationMutation,
  useDeleteInvestigationMutation,
  useIngestFileMutation,
} = api;
