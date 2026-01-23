import { CommonModule } from '@angular/common';
import { Component, Input, OnChanges } from '@angular/core';

@Component({
  selector: 'app-loading',
	standalone: true,
  templateUrl: './loader.component.html',
  styleUrls: ['./loader.component.scss'],
	imports: [ CommonModule ],
	host: {'class': 'plat-loader'},
})
export class LoaderComponent {

	@Input() extraClass: string = "large";
	// extra class:
	// inline, small, white

  constructor() { }

}
