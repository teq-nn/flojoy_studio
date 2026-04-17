import { useRouteError, Route, Routes } from "react-router-dom";
import "./App.css";
import { ErrorPage } from "@/renderer/ErrorPage";
import TestSequencerTab from "./routes/test_sequencer_panel/TestSequencerView";
import { useTheme } from "@/renderer/providers/theme-provider";
import { Layout } from "./routes/common/Layout";
import { Index } from "./routes/index";
import AuthPage from "./routes/auth/Auth";
import { Toaster } from "sonner";
import { SocketReceiver } from "./socket-receiver";

function ErrorBoundary() {
  const error: Error = useRouteError() as Error;
  return (
    <ErrorPage error={error} resetErrorBoundary={() => location.reload()} />
  );
}

const App = () => {
  const { resolvedTheme } = useTheme();

  return (
    <div>
      <Toaster theme={resolvedTheme} richColors closeButton />
      <SocketReceiver />
      <div className="titlebar flex h-8 items-center justify-center bg-background font-bold">
        Flojoy Studio
      </div>
      <Routes>
        <Route path="/" element={<Index />} />
        <Route path="/auth" element={<AuthPage startup />} />
        <Route
          path="/auth/user-switch"
          element={<AuthPage startup={false} />}
        />
        <Route path="/" element={<Layout />}>
          <Route
            path="/test-sequencer"
            element={<TestSequencerTab />}
            errorElement={<ErrorBoundary />}
          />
        </Route>
      </Routes>
    </div>
  );
};

export default App;
