# 02_visualize_peers.R
# Purpose: Generate peer benchmarking visualizations
# Output: "figures/peer_comparison_2024.png"

# Load libraries (suppress startup messages for cleaner terminal)
suppressPackageStartupMessages(library(tidyverse))

# 1. Load the Clean Data
# Note: Path is relative to project root
df <- read_csv("data/processed/bank_financials_clean.csv", show_col_types = FALSE)

# 2. Setup the output folder for charts
dir.create("figures", showWarnings = FALSE)

# 3. Filter for the Most Recent Year (Snapshot Analysis)
# We want to compare them as they stand *today* (or the latest full year)
latest_year <- max(df$Year)
latest_data <- df %>% 
  filter(Year == latest_year) %>%
  # Reshape data from "Wide" to "Long" format for easier plotting
  pivot_longer(cols = c(ROE, Net_Margin, Asset_Turnover),
               names_to = "Metric",
               values_to = "Value") %>%
  # Rename metrics for cleaner chart labels
  mutate(Metric = recode(Metric, 
                         "ROE" = "Return on Equity (ROE)",
                         "Net_Margin" = "Net Profit Margin",
                         "Asset_Turnover" = "Asset Turnover"))

# 4. Create the Chart (ggplot2)
p <- ggplot(latest_data, aes(x = Ticker, y = Value, fill = Ticker)) +
  # Create Bar Chart
  geom_col() +
  
  # Split into 3 separate panels (Facets)
  facet_wrap(~Metric, scales = "free_y") +
  
  # Add Labels
  labs(title = paste("Peer Benchmarking: Major US Banks (FY", latest_year, ")", sep=""),
       subtitle = "JPM vs. Peers across DuPont Drivers",
       y = "",
       x = "") +
  
  # JPM Style - Minimalist Theme
  theme_minimal() +
  theme(legend.position = "none",
        plot.title = element_text(face = "bold", size = 14),
        strip.text = element_text(face = "bold", size = 11)) +
  
  # Add JPM/Bank specific colors (approximate)
  scale_fill_manual(values = c("JPM" = "#0F4761", # JPM Blue
                               "BAC" = "#E31837", # BofA Red
                               "C"   = "#003B70", # Citi Blue
                               "WFC" = "#CD1309")) # Wells Red

# 5. Save the Plot
ggsave("figures/peer_comparison.png", plot = p, width = 10, height = 6)

print("Success: Chart saved to figures/peer_comparison.png")