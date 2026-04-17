import { useEffect } from "react";
import { env } from "@/env";
import { ServerStatus } from "@/renderer/types/socket";
import { useSocketStore } from "@/renderer/stores/socket";

const POLL_INTERVAL_MS = 2000;

export const SocketReceiver = () => {
  const setServerStatus = useSocketStore((state) => state.setServerStatus);

  useEffect(() => {
    let stopped = false;

    const poll = async () => {
      while (!stopped) {
        try {
          const res = await fetch(
            `http://${env.VITE_BACKEND_HOST}:${env.VITE_BACKEND_PORT}/health`,
          );
          if (res.ok) {
            setServerStatus(ServerStatus.STANDBY);
            return;
          }
        } catch {
          // server not up yet, keep polling
        }
        await new Promise((r) => setTimeout(r, POLL_INTERVAL_MS));
      }
    };

    poll();
    return () => {
      stopped = true;
    };
  }, [setServerStatus]);

  return null;
};
