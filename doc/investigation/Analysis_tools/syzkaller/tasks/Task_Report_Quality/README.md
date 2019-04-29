## Processing Syzkaller Logs

### General

First: get the syzkaller logs (stdout) from remote machine.
It's recommended to create a directory `results`, containing subdirectories for each experiment you did.

example folder structure
```
	results/
		10h_experiment/
			run_1_ext4.log
			run_2_ext4.log
			run_1_btrfs.log
			run_2_btrfs.log
		6h_4.4_experiment/
			run_1_ext4.log
			run_1_xfs.log
```

### process_sk_logs.py

You can then parse these logs into useful data (in csv format) by running `process_sk_logs.py`.
It takes an arbitrary number of files as arguments when you pass the `--csv` flag.

e.g.:
```
process_sk_logs.py --csv \
	results/10h_experiment/run_1_ext4.log \
	results/10h_experiment/run_2_ext4.log \
	results/10h_experiment/run_1_btrfs.log \
	results/10h_experiment/run_2_btrfs.log
```

As you can see these can become quite many files, so it's best to use wildcards and shell expansion (if your shell supports it)

The new directory structure will look like the following:
```
	results/
		10h_experiment/
			run_1_ext4.log
			run_1_ext4.log.csv
			run_2_ext4.log
			run_2_ext4.log.csv
			run_1_btrfs.log
			run_1_btrfs.log.csv
			run_2_btrfs.log
			run_2_btrfs.log.csv
```

### plot.R

Using plot.R is now really easy, because you only need to pass the path to the .csv files:

```
plot.R results/10h_experiment/
```

A heatmap for every unique file system will be created under the name `heatmap_<system>.png`, as well as `plots.png` containing overall data.


## Generating comparison data

Simply move `get_comparison_data.sh` to a linux-stable tree and execute it.
Then form a `comparison_data.csv` file from the output with the following columns: `version` `filesystem` and `patches`


## Correlating

Simply use the provided `plot_correlation.R` script, to see if there is any correlation between patches and syzkaller findings in different filesystems.
