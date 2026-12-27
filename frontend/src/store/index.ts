import { configureStore } from '@reduxjs/toolkit';

import aiReducer from '../features/ai-panel/aiSlice';
import formReducer from '../features/investigations/formSlice';
import { api } from '../services/api';

export const makeStore = () =>
  configureStore({
    reducer: { [api.reducerPath]: api.reducer, form: formReducer, ai: aiReducer },
    middleware: (getDefault) => getDefault().concat(api.middleware),
  });

export const store = makeStore();

export type AppStore = ReturnType<typeof makeStore>;
export type RootState = ReturnType<AppStore['getState']>;
export type AppDispatch = AppStore['dispatch'];
