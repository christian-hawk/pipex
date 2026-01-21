import { Component } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';

@Component({
  selector: 'app-estate-info',
  imports: [
		SharedModule,
	],
  templateUrl: './estate-info.html',
  styleUrl: './estate-info.scss',
})
export class EstateInfo {

}
