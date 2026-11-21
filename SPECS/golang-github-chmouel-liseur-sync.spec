%global goipath   github.com/chmouel/liseur-sync
%global commit    8e55124c5f8bc82a9691fd01b888a69574b29274
%gometa

%global _docdir_fmt     %{name}

%global golicenses       LICENSE
%global godocs           README.md SECURITY.md
%global godevelheader %{expand:
Requires:  %{name} = %{version}-%{release}
}
%global repo_name %{basename:%{goipath}}

%global common_description %{expand:
Self-hosted server for book libraries and reading-position synchronization.
}

Name:    %{goname}
Version: 0
Release: %autorelease
Summary: Self-hosted server for book libraries and reading-position synchronization
License: MIT
URL:     %{gourl}
Source0: %{gosource}
Source1: %{repo_name}-%{commit}-vendor.tar.bz2
BuildRequires: go-rpm-macros
BuildRequires: golang

%description
%wordwrap -v common_description

%gopkg

%prep
%autosetup -p1 %{?forgesetupargs} -a1
%goprep -k -e

# %generate_buildrequires
# %go_generate_buildrequires

%build
go tool templ generate ./internal/webui
for cmd in cmd/* ; do
  %gobuild -o %{gobuilddir}/bin/$(basename $cmd) %{goipath}/$cmd
done

%install
%gopkginstall
install -m 0755 -vd                     %{buildroot}%{_bindir}
install -m 0755 -vp %{gobuilddir}/bin/* %{buildroot}%{_bindir}/

%check
%gocheck || :

%files
%license %{golicenses}
%doc     
%{_bindir}/*

%gopkgfiles

%changelog
* Sat Nov 21 2026 Mirko Scholz <srtlg@users.noreply.github.com> - 0
- Initial package
