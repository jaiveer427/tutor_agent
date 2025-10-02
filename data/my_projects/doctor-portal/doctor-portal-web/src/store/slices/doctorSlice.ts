import { createSlice, type PayloadAction } from '@reduxjs/toolkit';

interface Doctor {
  id: string;
  name: string;
  specialty: string;
  availability: string[];
}

const initialState: Doctor[] = [];

const doctorSlice = createSlice({
  name: 'doctors',
  initialState,
  reducers: {
    setDoctors(state, action: PayloadAction<Doctor[]>) {
      return action.payload;
    },
  },
});

export const { setDoctors } = doctorSlice.actions;
export default doctorSlice.reducer;
