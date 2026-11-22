use strict;
use warnings;

my $FF = '/c/Users/MaxSp/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg.Essentials_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.0.2-essentials_build/bin/ffmpeg.exe';
my ($img, $x, $y, $w, $h, $label) = @ARGV;

my %proto = (
	bg     => [79, 118, 149],
	roof   => [143, 69, 46],
	wall   => [220, 200, 173],
	beam   => [96, 74, 52],
	stone  => [150, 140, 130],
	sail   => [236, 226, 198],
	window => [74, 81, 81],
	door   => [165, 128, 90],
	frame  => [145, 120, 93],
);

my $raw = `"$FF" -v error -i "$img" -vf crop=$w:$h:$x:$y -f rawvideo -pix_fmt rgb24 -`;
my @px = unpack('C*', $raw);
my (%box, %count);
my @row;
for my $j (0 .. $h - 1) {
	for my $i (0 .. $w - 1) {
		my $p = ($j * $w + $i) * 3;
		my @c = @px[$p .. $p + 2];
		my $dbg = 0;
		$dbg += ($c[$_] - $proto{bg}[$_]) ** 2 for 0 .. 2;
		if ($dbg < 1600) { $count{bg}++; next }
		my ($best, $bd) = ('', 1e9);
		for my $k (grep { $_ ne "bg" } keys %proto) {
			my $d = 0;
			$d += ($c[$_] - $proto{$k}[$_]) ** 2 for 0 .. 2;
			($best, $bd) = ($k, $d) if $d < $bd;
		}
		$count{$best}++;
		next if $best eq 'bg';
		$row[$j]{min} = $i if !defined $row[$j]{min} || $i < $row[$j]{min};
		$row[$j]{max} = $i if !defined $row[$j]{max} || $i > $row[$j]{max};
		my $b = $box{$best} //= [$i, $j, $i, $j];
		$b->[0] = $i if $i < $b->[0];
		$b->[1] = $j if $j < $b->[1];
		$b->[2] = $i if $i > $b->[2];
		$b->[3] = $j if $j > $b->[3];
	}
}
my ($top, $bottom);
for my $j (0 .. $h - 1) {
	next unless $row[$j];
	$top //= $j;
	$bottom = $j;
}
printf "## %s (crop %dx%d at %d,%d) silhouette rows %d..%d\n", $label, $w, $h, $x, $y, $top // -1, $bottom // -1;
for my $k (sort { $count{$b} <=> $count{$a} } keys %count) {
	next if $k eq 'bg';
	my $b = $box{$k};
	printf "  %-6s %6d px  x %3d..%3d  y %3d..%3d\n", $k, $count{$k}, @$b[0, 2, 1, 3];
}
my $step = int(($bottom - $top) / 12) || 1;
for (my $j = $top; $j <= $bottom; $j += $step) {
	printf "  row %3d: %3d..%3d (w %3d)\n", $j, $row[$j]{min}, $row[$j]{max}, $row[$j]{max} - $row[$j]{min} if $row[$j];
}
