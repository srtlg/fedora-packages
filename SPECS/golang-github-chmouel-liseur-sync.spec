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

This package sets up a local server that serves files from /srv/liseur-sync
}

Name:    %{goname}
Version: 0
Release: %autorelease
Summary: Self-hosted server for book libraries and reading-position synchronization
License: MIT
URL:     %{gourl}
Source0: %{gosource}
Source1: %{repo_name}-%{commit}-vendor.tar.bz2
Source2: %{repo_name}.sysusers
Source3: %{repo_name}.service
Source4: %{repo_name}.toml

BuildRequires: go-rpm-macros
BuildRequires: golang
BuildRequires: systemd-rpm-macros
BuildRequires: systemd
Requires(post):   policycoreutils-python-utils
Requires(postun): policycoreutils-python-utils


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
install -D -p -m 0644 %{SOURCE2} %{buildroot}%{_sysusersdir}/%{repo_name}.conf
install -D -p -m 0644 %{SOURCE3} %{buildroot}%{_unitdir}/%{repo_name}.service

install -d -m 0750 %{buildroot}%{_sysconfdir}/%{repo_name}
install -p -m 0640 %{SOURCE4} %{buildroot}%{_sysconfdir}/%{repo_name}/config.toml

install -d -m 0750 %{buildroot}/srv/%{repo_name}
install -d -m 0750 %{buildroot}/srv/%{repo_name}/books
install -d -m 0750 %{buildroot}/srv/%{repo_name}/data
install -d -m 0700 %{buildroot}/srv/%{repo_name}/data/cache

%pre
%sysusers_create_compat %{SOURCE3}

%post
%systemd_post %{repo_name}.service
semanage fcontext -a -t httpd_sys_rw_content_t "/srv/%{repo_name}(/.*)?" 2>/dev/null || \
    semanage fcontext -m -t httpd_sys_rw_content_t "/srv/%{repo_name}(/.*)?" 2>/dev/null || :
restorecon -R /srv/%{repo_name} 2>/dev/null || :

%preun
%systemd_preun %{repo_name}.service

%postun
%systemd_postun_with_restart %{repo_name}.service
if [ "$1" -eq 0 ]; then
    semanage fcontext -d "/srv/%{repo_name}(/.*)?" 2>/dev/null || :
fi

%check
%gocheck || :

%files
%license %{golicenses}
%doc     
%{_bindir}/*
%{_sysusersdir}/%{repo_name}.conf
%{_unitdir}/%{repo_name}.service
%dir %attr(0750, %{repo_name}, %{repo_name}) %{_sysconfdir}/%{repo_name}
%config(noreplace) %attr(0640, root, %{repo_name}) %{_sysconfdir}/%{repo_name}/config.toml
%dir %attr(0750, %{repo_name}, %{repo_name}) /srv/%{repo_name}
%dir %attr(0750, %{repo_name}, %{repo_name}) /srv/%{repo_name}/books
%dir %attr(0750, %{repo_name}, %{repo_name}) /srv/%{repo_name}/data
%dir %attr(0700, %{repo_name}, %{repo_name}) /srv/%{repo_name}/data/cache

%gopkgfiles

%changelog
* Sat Nov 21 2026 Mirko Scholz <srtlg@users.noreply.github.com> - 0
- Initial package
