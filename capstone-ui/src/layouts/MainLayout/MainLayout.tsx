import React from "react";
import {
  Box,
  Drawer,
  Toolbar,
  Divider,
  useMediaQuery,
  Theme,
} from "@mui/material";
import { Outlet } from "react-router-dom";
import ChatList from "@/components/ChatList/ChatList";
import NavBar from "@/components/NavBar/NavBar";

interface MainLayoutProps {
  darkMode: boolean;
  onToggleTheme: () => void;
}

const drawerWidth = 240;

const MainLayout: React.FC<MainLayoutProps> = ({ darkMode, onToggleTheme }) => {
  const [mobileOpen, setMobileOpen] = React.useState(false);

  const isSmallScreen = useMediaQuery((theme: Theme) =>
    theme.breakpoints.down("md"),
  );

  const handleDrawerToggle = () => {
    setMobileOpen(!mobileOpen);
  };

  const drawerContent = (
    <Box>
      <Toolbar />
      <Divider />
      <ChatList />
    </Box>
  );

  return (
    <Box sx={{ display: "flex" }}>
      <NavBar
        onMenuClick={handleDrawerToggle}
        darkMode={darkMode}
        onToggleTheme={onToggleTheme}
      />

      <Box
        component="nav"
        sx={{
          width: { md: drawerWidth },
          flexShrink: { sm: 0 },
        }}
      >
        <Drawer
          variant={isSmallScreen ? "temporary" : "permanent"}
          open={isSmallScreen ? mobileOpen : true}
          onClose={handleDrawerToggle}
          ModalProps={{ keepMounted: true }}
          sx={{
            display: { xs: "block", md: "block" },
            "& .MuiDrawer-paper": {
              width: drawerWidth,
              boxSizing: "border-box",
            },
          }}
        >
          {drawerContent}
        </Drawer>
      </Box>

      {/* Main content area */}
      <Box
        component="main"
        sx={{
          flexGrow: 1,
          p: 3,
          width: { md: `calc(100% - ${drawerWidth}px)` },
        }}
      >
        <Toolbar />
        <Outlet />
      </Box>
    </Box>
  );
};

export default MainLayout;
