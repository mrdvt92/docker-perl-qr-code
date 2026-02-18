#!/usr/bin/perl
use strict;
use warnings;
use Imager::QRCode qw{};
use MIME::Base64 qw{};
use CGI::Widgets 2.04; #tab_group active flag
{package CGI::Widgets; no warnings 'redefine'; sub _Menu {''}; sub banner {''}}

my $URL           = 'https://github.com/mrdvt92';
my $html          = CGI::Widgets->new(title=>'QR Generator');
my $casesensitive = 1;
my $tab           = $html->cgi->param('tab') || '';
my @settings      = (
                      [
                       'Encoding Level',
                       $html->popup_menu(-name    => 'level',
                                         -labels  => [L=> 'L: Low', M => 'M: Medium', Q => 'Q: Quartile', H => 'H: High'],
                                         -default => 'H'),
                      ],
                      [
                       'Module Size',
                       $html->popup_menu(-name    => 'size',
                                         -labels  => [map {$_ => "$_ x $_ px"} 1 .. 8],
                                         -default => '8'),
                      ],
                    );

my %qr_img = ();
my @display = ();
my $size    = $html->cgi->param('size')  || 8;
my $level   = $html->cgi->param('level') || 'H';
if ($tab  eq 'url') {
  my $url = $html->cgi->param('url') || $URL;
  my $src = qr_img_src(data=>$url, level=>$level, size=>$size);
  $qr_img{$tab} = [
                   ['URL'  => $url                      ],
                   ['QR Code' => $html->cgi->img({-src=>$src})],
                  ];
} elsif ($tab  eq 'wifi') {
  #["Wi-Fi",     "WIFI:T:WPA;S:{SSID};P:{PASSWORD};;"],
  my $ssid    = $html->cgi->param('ssid');
  my $hide    = $html->cgi->param('hide');
  my $pass    = $html->cgi->param('pass');
  my $type    = $html->cgi->param('type');
  $pass =~ s/[\\;,:]/\\$&/g; #encodeing list from https://bugs.launchpad.net/qreator/+bug/1208033
  my $uri  = 'WIFI:';         #scheme for QR code is upper case
     $uri .= "S:$ssid;";       #required
     $uri .= "T:$type;";       #required even if empty string
     $uri .= "P:$pass;" if $type =~ m/\A(WPA|WEP)\Z/;
     $uri .= 'H:true;'  if $hide;
     $uri .= ';';
  my $src  = qr_img_src(data=>$uri, level=>$level, size=>$size);
  $qr_img{$tab} = [
                   ['Wi-Fi'   => $uri                   ],
                   ['QR Code' => $html->cgi->img({-src=>$src})],
                  ];
} elsif ($tab  eq 'tele') {
  #require vCard;
  #["Telephone", "TEL:+1-800-555-0123"               ],
  my $phone = $html->cgi->param('phone') // 'phone';
  my $uri   = "TEL:$phone";
  my $src   = qr_img_src(data=>$uri, level=>$level, size=>$size, casesensitive=>0);
  $qr_img{$tab} = [
                   ['Telephone' => $uri                   ],
                   ['QR Code'   => $html->cgi->img({-src=>$src})],
                  ];
} elsif ($tab eq 'text') {
  my $text = $html->cgi->param('text') // 'n/a';
  my $src   = qr_img_src(data=>$text, level=>$level, size=>$size);
  $qr_img{$tab} = [
                   ['Text'    => $html->cgi->pre($text)       ],
                   ['QR Code' => $html->cgi->img({-src=>$src})],
                  ];
}

$html->push(
  $html->tab_group([
    {
     label   => 'URL',
     active  => $tab eq 'url' ? 1 : 0,
     content => join('',
                  $html->form(
                    $html->cgi->hidden(-name=>'tab', -value=>'url', -override=>1),
                    $html->table(
                      @settings,
                      ['URL'   => $html->cgi->textfield(-name=>'url', size=>50, default=>$URL)],
                    ),
                    $html->cgi->submit(-name=>'function', -value=>'Generate!'),
                  ),
                  $qr_img{'url'} ? $html->frame('Output', $html->table(@{$qr_img{'url'}})): (),
                ),
    },
    {
     label   => 'Wi-Fi',
     active  => $tab eq 'wifi' ? 1 : 0,
     content => join('',
                  $html->form(
                    $html->cgi->hidden(-name=>'tab', -value=>'wifi', -override=>1),
                    $html->table(
                      @settings,
                      ['Wi-Fi' => $html->tablename(
                                    ['SSID', 'Hidden', 'Password', 'Type'],
                                    [
                                      $html->cgi->textfield(-name=>'ssid', size=>20, -maxlength=>32),
                                      $html->cgi->checkbox(-name=>'hide', -label=>''),
                                      $html->cgi->textfield(-name=>'pass', size=>20, -maxlength=>63),
                                      join('', $html->cgi->radio_group(-name=>'type', -values=>['WPA', 'WEP', ''], default=>'WPA', -labels=>{''=>'none'}, -linebreak=>1)),
                                    ],
                                  ),
                      ],
                    ),
                    $html->cgi->submit(-name=>'function', -value=>'Generate!'),
                  ),
                  $qr_img{'wifi'} ? $html->frame('Output', $html->table(@{$qr_img{'wifi'}})): (),
                ),
    },
    {
     label   => 'Telephone',
     active  => $tab eq 'tele' ? 1 : 0,
     content => join('',
                  $html->form(
                    $html->cgi->hidden(-name=>'tab', -value=>'tele', -override=>1),
                    $html->table(
                      @settings,
                      ['Telephone' => $html->cgi->textfield(-name=>'phone', size=>30, default=>'+1-800-555-0123')],
                    ),
                    $html->cgi->submit(-name=>'function', -value=>'Generate!'),
                  ),
                  $qr_img{'tele'} ? $html->frame('Output', $html->table(@{$qr_img{'tele'}})): (),
                ),
    },
#   {
#    label   => 'vCard',
#    active  => $tab eq 'vcard' ? 1 : 0,
#    content => join('',
#                 $html->form(
#                   $html->cgi->hidden(-name=>'tab', -value=>'vcard', -override=>1),
#                   $html->table(
#                     @settings,
#                     ['vCard' => $html->table(
#                                   ['Last Name',      'input'],
#                                   ['First Name',     'input'],
#                                   ['Phone (mobile)', 'input'],
#                                   ['Phone (work)',   'input'],
#                                   ['Phone (home)',   'input'],
#                                   ['Email (home)',   'input'],
#                                   ['Email (work)',   'input'],
#                                   ['Address (home)', 'input'],
#                                 ),
#                     ],
#                   ),
#                   $html->cgi->submit(-name=>'function', -value=>'Generate!'),
#                 ),
#                 $qr_img{'vcard'} ? $html->frame('Output', $html->table(@{$qr_img{'vcard'}})): (),
#               ),
#   },
    {
     label   => 'Text',
     active  => $tab eq 'text' ? 1 : 0,
     content => join('',
                  $html->form(
                    $html->cgi->hidden(-name=>'tab', -value=>'text', -override=>1),
                    $html->table(
                      @settings,
                      ['Text' => $html->cgi->textarea(-name=>'text', rows=>20, columns=>50, default=>'')],
                    ),
                    $html->cgi->submit(-name=>'function', -value=>'Generate!'),
                  ),
                  $qr_img{'text'} ? $html->frame('Output', $html->table(@{$qr_img{'text'}})): (),
                ),
    },
  ])
);

print $html->render;

sub qr_img_src {
  my %opt           = @_;
  my $casesensitive = $opt{'casesensitive'} || 1;
  my $size          = $opt{'size'}          || 8;
  my $level         = $opt{'level'}         || 'H';
  my $data          = $opt{'data'}          || 'n/a';

  my $imager  = Imager::QRCode->new(casesensitive => $casesensitive, vesion=>1, level => $level, size => $size);
  my $img     = $imager->plot($data);
  my $png     = '';
  $img->write(data => \$png, type => 'png') or die 'Failed to write: ' . $img->errstr;
  my $src     = sprintf('data:image/png;base64,%s', MIME::Base64::encode_base64($png, ''));
  return $src;
}
