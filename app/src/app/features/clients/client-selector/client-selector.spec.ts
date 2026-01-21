import { ComponentFixture, TestBed } from '@angular/core/testing';

import { ClientSelector } from './client-selector';

describe('ClientSelector', () => {
  let component: ClientSelector;
  let fixture: ComponentFixture<ClientSelector>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [ClientSelector]
    })
    .compileComponents();

    fixture = TestBed.createComponent(ClientSelector);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
