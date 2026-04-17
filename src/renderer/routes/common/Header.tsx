import { memo } from "react";
import HeaderTab from "./HeaderTab";
import { HEADER_HEIGHT } from "./Layout";

const Header = () => {
  return (
    <div
      style={{ height: HEADER_HEIGHT }}
      className="flex flex-row gap-4 whitespace-nowrap"
    >
      <img
        className="h-20 w-20 object-cover"
        src="assets/logo.png"
        alt="Logo"
      />
      <HeaderTab to="/test-sequencer" tabName="Test Sequencer">
        <div data-testid="test-sequencer-btn">Test Sequencer</div>
      </HeaderTab>
      <div className="grow" />
    </div>
  );
};

export default memo(Header);
