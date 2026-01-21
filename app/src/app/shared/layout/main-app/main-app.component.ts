import { ChangeDetectionStrategy, ChangeDetectorRef, Component, OnInit, ViewEncapsulation, importProvidersFrom } from '@angular/core';

import { CommonModule, Location } from '@angular/common';
import { RouterOutlet } from '@angular/router';
import { SidebarComponent } from '../../components/sidebar/sidebar.component';
import { ToastModule } from 'primeng/toast';
import { AppTopbar } from '../../components/topbar/topbar.component';
import { LayoutService, MenuMode } from '@app/services/layout/layout.service';
import { ConfirmDialog } from 'primeng/confirmdialog';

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
export class MainAppComponent implements OnInit {
	public menuMode: MenuMode = "hide";

	constructor(
		private _location: Location,
		private cdr: ChangeDetectorRef,
		public layout: LayoutService,
	) {
	}

	ngOnInit() {
		this.menuMode = this.layout.menuMode;
		this.getCurrentPageName();
		this.layout.menuModeChange.subscribe((mode) => {
			this.menuMode = mode;
			console.log("change menu mode");
			this.cdr.markForCheck();
		});
	}

	public getCurrentPageName():void{       
		let url = this._location.path();
		let hash = (typeof window !== 'undefined' && window.location.hash) ? '#' : '';
	}

	public ngAfterViewInit(): void {
	}

}
