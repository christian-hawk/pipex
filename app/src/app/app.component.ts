import { Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { DialogService } from 'primeng/dynamicdialog';

@Component({
	selector: 'app-root',
	imports: [
		RouterOutlet,
	],
	providers: [
		DialogService,
	],
	template: `
		<router-outlet></router-outlet>
	`,
	styles: ``,
})
export class App {
	title = 'Evexia';
}
