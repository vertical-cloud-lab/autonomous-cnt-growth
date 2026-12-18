# Uniform-fill boundary against the forest's tortuosity (simulation)

Highest substrate temperature (C) at which the fill when the top seals stays at 0.9 or more, by forest height (none: below 0.9 at every temperature from 750 C). Runs whose top had not sealed after 12 h (750 C with the tallest cold-wall forests) are left out (null in the JSON).

| scenario | tortuosity | 50 µm | 72 µm | 105 µm | 151 µm | 219 µm | 316 µm | 457 µm | 661 µm | 956 µm | 1383 µm | 2000 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| hot-wall furnace (BYU-like) | 0.54 | 855 | 853 | 852 | 850 | 848 | 843 | 837 | 828 | 814 | 797 | 777 |
| hot-wall furnace (BYU-like) | 1 | 834 | 833 | 832 | 830 | 828 | 825 | 818 | 808 | 794 | 777 | 755 |
| hot-wall furnace (BYU-like) | 4.4 | 789 | 788 | 787 | 786 | 784 | 781 | 775 | 763 | none | none | none |
| cold-wall, preheater on | 0.54 | 862 | 863 | 865 | 868 | 872 | 877 | 880 | 882 | 882 | 882 | 880 |
| cold-wall, preheater on | 1 | 841 | 842 | 844 | 848 | 852 | 855 | 858 | 859 | 859 | 858 | 856 |
| cold-wall, preheater on | 4.4 | 795 | 796 | 799 | 802 | 805 | 807 | 809 | 809 | 807 | 804 | 801 |
| cold-wall, preheater off | 0.54 | >= 1000 | >= 1000 | >= 1000 | >= 1000 | >= 1000 | 994 | 973 | 954 | 937 | 925 | 915 |
| cold-wall, preheater off | 1 | >= 1000 | >= 1000 | >= 1000 | >= 1000 | 984 | 961 | 939 | 921 | 905 | 892 | 882 |
| cold-wall, preheater off | 4.4 | 998 | 979 | 957 | 933 | 909 | 886 | 865 | 848 | 832 | 820 | 811 |

Run time 105.2 s. Command: `python map_tortuosity.py`. Figure: out/fig_map_tortuosity.png.
