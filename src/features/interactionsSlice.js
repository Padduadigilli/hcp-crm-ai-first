import { createAsyncThunk, createSlice } from '@reduxjs/toolkit';
import axios from 'axios';

const initialState = {
  items: [],
  loading: false,
  error: null,
  agentResponse: null,
  chatHistory: [],
};

export const fetchInteractions = createAsyncThunk('interactions/fetchInteractions', async () => {
  const response = await axios.get('/api/interactions');
  return response.data.items;
});

export const createInteraction = createAsyncThunk('interactions/createInteraction', async (payload) => {
  const response = await axios.post('/api/interactions', payload);
  return response.data;
});

export const editInteraction = createAsyncThunk('interactions/editInteraction', async ({ id, payload }) => {
  const response = await axios.put(`/api/interactions/${id}`, payload);
  return { id, ...response.data };
});

export const runAgentChat = createAsyncThunk('interactions/runAgentChat', async (message) => {
  const response = await axios.post('/api/agent/chat', { message });
  return response.data;
});

const interactionsSlice = createSlice({
  name: 'interactions',
  initialState,
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchInteractions.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.loading = false;
        state.items = action.payload;
      })
      .addCase(fetchInteractions.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
      })
      .addCase(createInteraction.fulfilled, (state, action) => {
        state.items.unshift(action.payload);
        state.agentResponse = {
          response: 'Interaction logged successfully.',
          interaction: action.payload,
        };
      })
      .addCase(runAgentChat.fulfilled, (state, action) => {
        const payload = action.payload || {};
        if (Array.isArray(payload.created_interactions) && payload.created_interactions.length) {
          state.items = [...payload.created_interactions, ...state.items];
        }

        const userMessage = action.meta.arg;
        if (userMessage) {
          state.chatHistory.push({ role: 'user', text: userMessage });
        }

        state.chatHistory.push({
          role: 'assistant',
          text: payload.response || 'Agent processed your request.',
        });

        state.agentResponse = payload;
      })
      .addCase(editInteraction.fulfilled, (state, action) => {
        const updatedIndex = state.items.findIndex((item) => item.id === action.payload.id);
        if (updatedIndex !== -1) {
          state.items[updatedIndex] = action.payload;
        }
        state.agentResponse = action.payload;
      });
  },
});

export default interactionsSlice.reducer;
