import { ChangeDetectionStrategy, Component, OnInit, ViewEncapsulation } from '@angular/core';

import { CommonModule, Location } from '@angular/common';
import { ActivatedRoute, NavigationEnd, Router, RouterOutlet } from '@angular/router';
import { SidebarComponent } from '../../components/sidebar/sidebar.component';
import { ToastModule } from 'primeng/toast';
import { AppTopbar } from '../../components/topbar/topbar.component';
import { LayoutService, MenuMode } from '@app/services/layout/layout.service';
import { ConfirmDialog } from 'primeng/confirmdialog';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { filter, map, startWith, switchMap } from 'rxjs';
import { AppState } from '@app/app.state';

const imports = [
	CommonModule,
	RouterOutlet,
	AppTopbar,
	SidebarComponent,
	ToastModule,
	ConfirmDialog,
];

@Component({
	selector: 'app-layout-main',
	standalone: true,
	encapsulation: ViewEncapsulation.None,
	changeDetection: ChangeDetectionStrategy.OnPush,
	templateUrl: './main-app.component.html',
	styleUrls: ['./main-app.component.scss'],
	imports,
})
export class MainAppComponent extends BaseAppComponent implements OnInit {
	public title: string = "";
	public menuMode: MenuMode = "hide";

	constructor(
		private state: AppState,
		public layout: LayoutService,
	) { super(); }

	ngOnInit() {
		this.menuMode = this.layout.menuMode;
		this.layout.menuModeChange.subscribe((mode) => {
			this.menuMode = mode;
			console.log("change menu mode");
			this.refresh();
		});
		this.state.subscribe("title", (title: string) => { this.title = title; this.refresh(); });
	}

	public ngAfterViewInit(): void {
	}

}
