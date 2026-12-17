# Six handshakes

Python code for the article "Are you only 6 handshakes away from the prime minister?"

| File | What it does |
| --- | --- |
| `handshakes.py` | Finds the path lengths in your own social network |
| `make_school_graph.py` | Draws the Spanish high school network and calculates its statistics |
| `make_path_figure.py` | Draws the paths between two students in the school |

You need [Python 3](https://www.python.org/downloads/). To get the code, press **Code**, then **Download ZIP**, unzip it, and open a terminal in that folder. On Windows, type `python` instead of `python3`.

## Try your own network

1. In the same folder, make a text file called `friends.csv`. Put one friendship on each line, with a comma between the names:

   ```
   Reader,Anna
   Reader,Charlie
   Anna,Dan
   Charlie,Emma
   Dan,Emma
   ```

2. Find the average and maximum shortest path length:

   ```
   python3 handshakes.py friends.csv
   ```

3. Find the shortest path between two people:

   ```
   python3 handshakes.py friends.csv Reader Emma
   ```

   This prints `Reader - Charlie - Emma` and `Handshakes: 2`.

## Draw the school network

1. Install the two packages these scripts use:

   ```
   python3 -m pip install networkx matplotlib
   ```

2. Download the school data, [1.csv.zip](https://networks.skewed.de/net/spanish_highschools/files/1.csv.zip) (32 KB). It is network "1" on [this page](https://networks.skewed.de/net/spanish_highschools).

3. Unzip it. Make a folder called `data` next to the scripts, with a folder called `school1` inside it, and move `nodes.csv` and `edges.csv` there:

   ```
   data/school1/nodes.csv
   data/school1/edges.csv
   ```

   On a Mac or Linux, these commands do steps 2 and 3 for you:

   ```
   curl -L -O https://networks.skewed.de/net/spanish_highschools/files/1.csv.zip
   mkdir -p data/school1
   unzip 1.csv.zip -d data/school1
   ```

4. Draw the whole school. This saves `school1.pdf` and `school1.png`, and prints the statistics:

   ```
   python3 make_school_graph.py data/school1 school1
   ```

5. Draw the paths between two students. This saves `school1_paths.pdf` and `school1_paths.png`:

   ```
   python3 make_path_figure.py data/school1 school1_paths
   ```

   To choose the students, add their numbers from `nodes.csv`, for example `142 362`.

A friendship counts only if both students rated each other positively. This leaves 357 of the 409 students. Don't use the school's `edges.csv` with `handshakes.py`, because that file also contains negative ratings.

## Credits

- **Data:** M. Ruiz-García et al., "Triadic influence as a proxy for compatibility in social relationships", *PNAS* 120(13), e2215041120 (2023). [Dataset on Zenodo](https://doi.org/10.5281/zenodo.7647000), licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Code and this README** were written with Claude (Anthropic).
