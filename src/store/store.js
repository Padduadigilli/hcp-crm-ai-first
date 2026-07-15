import { configureStore } from '@reduxjs/toolkit';
import interactionsReducer from '../features/interactionsSlice';

export default configureStore({
  reducer: {
    interactions: interactionsReducer,
  },
});
