import { create } from "zustand";
import { ServerStatus, ServerStatusEnum } from "@/renderer/types/socket";

type State = {
  serverStatus: ServerStatusEnum;
};

type Actions = {
  setServerStatus: (val: ServerStatusEnum) => void;
};

export const useSocketStore = create<State & Actions>()((set) => ({
  serverStatus: ServerStatus.CONNECTING,
  setServerStatus: (val) => {
    set({ serverStatus: val });
  },
}));
